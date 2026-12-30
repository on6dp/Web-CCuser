#!/usr/bin/env python3
"""
cc-ws-bridge.py - relais WebSocket -> telnet pour la page « CC User Web ».

Un navigateur ne peut pas ouvrir de connexion telnet. Ce petit relais
(Python 3, bibliotheque standard uniquement, rien a installer) ecoute en
local sur 127.0.0.1:8765 ; nginx lui passe les connexions WebSocket de
https://cluster.op0p.be/ccws?node=OP0P et le relais ouvre la session
telnet vers le noeud demande, puis recopie le texte dans les deux sens.

Seuls les noeuds de la liste NODES ci-dessous sont joignables (pas de
relais ouvert vers n'importe quelle adresse).
"""
import asyncio
import hmac
import base64
import ipaddress
import json
import socket
import time
import hashlib
import logging
import os
import struct
import urllib.parse

LISTEN_HOST = os.environ.get("CCWS_HOST", "127.0.0.1")
LISTEN_PORT = int(os.environ.get("CCWS_PORT", "8765"))
MAX_CLIENTS = int(os.environ.get("CCWS_MAX_CLIENTS", "10"))

# Noeuds autorises : nom -> (hote, port telnet)
NODES = {
    "OP0P": ("op0p.no-ip.org", 8000),
    "VE7CC-1": ("ve7cc.net", 23),
    "ON0DXC": ("on0dxc.no-ip.org", 7300),
}
# Noeuds ajoutes depuis la page (Config > Node Connections > Add) : adresse publique seulement,
# port telnet de cluster (23 ou 1024-65535), jamais une adresse privee ou locale.
ALLOW_CUSTOM = os.environ.get("CCWS_ALLOW_CUSTOM", "1") == "1"
UPDATE_FLAG = os.environ.get("CCWS_UPDATE_FLAG", "/run/ccuser/update-request")
# Cle du sysop pour lancer la mise a jour depuis la page (creee par cc-ws-bridge.service au demarrage)
UPDATE_KEY_FILE = os.environ.get("CCWS_UPDATE_KEY_FILE", "/etc/ccuser/update.key")
_last_update = 0.0
# Pour les tests locaux : CCWS_EXTRA_NODE="TEST=127.0.0.1:7300,AUTRE=127.0.0.1:7301"
for _item in filter(None, os.environ.get("CCWS_EXTRA_NODE", "").split(",")):
    _n, _hp = _item.split("=", 1)
    _h, _p = _hp.rsplit(":", 1)
    NODES[_n.strip()] = (_h, int(_p))

WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
MAX_FRAME = 64 * 1024
IAC, DONT, DO, WONT, WILL, SB, SE = 255, 254, 253, 252, 251, 250, 240

log = logging.getLogger("ccws")
clients = 0


class WsClosed(Exception):
    pass


async def ws_send(writer, payload, opcode=0x1):
    if isinstance(payload, str):
        payload = payload.encode("utf-8")
    n = len(payload)
    if n < 126:
        head = struct.pack("!BB", 0x80 | opcode, n)
    elif n < 65536:
        head = struct.pack("!BBH", 0x80 | opcode, 126, n)
    else:
        head = struct.pack("!BBQ", 0x80 | opcode, 127, n)
    writer.write(head + payload)
    await writer.drain()


async def ws_recv(reader):
    """Renvoie (opcode, donnees) d'un message complet (fragments reassembles)."""
    data = b""
    first_op = None
    while True:
        b1, b2 = await reader.readexactly(2)
        fin, op = b1 & 0x80, b1 & 0x0F
        masked, n = b2 & 0x80, b2 & 0x7F
        if n == 126:
            (n,) = struct.unpack("!H", await reader.readexactly(2))
        elif n == 127:
            (n,) = struct.unpack("!Q", await reader.readexactly(8))
        if n > MAX_FRAME:
            raise WsClosed("trame trop grande")
        mask = await reader.readexactly(4) if masked else b"\0\0\0\0"
        raw = await reader.readexactly(n)
        chunk = bytes(c ^ mask[i % 4] for i, c in enumerate(raw))
        if op >= 0x8:  # trames de controle : jamais fragmentees
            return op, chunk
        if first_op is None:
            first_op = op
        data += chunk
        if len(data) > MAX_FRAME:
            raise WsClosed("message trop grand")
        if fin:
            return first_op, data


def strip_telnet(buf, reply):
    """Retire les sequences telnet IAC ; refuse poliment toute option."""
    out = bytearray()
    i = 0
    while i < len(buf):
        c = buf[i]
        if c != IAC:
            out.append(c)
            i += 1
            continue
        if i + 1 >= len(buf):
            break
        cmd = buf[i + 1]
        if cmd == IAC:
            out.append(IAC)
            i += 2
        elif cmd in (DO, DONT, WILL, WONT):
            if i + 2 >= len(buf):
                break
            opt = buf[i + 2]
            if cmd == DO:
                reply += bytes([IAC, WONT, opt])
            elif cmd == WILL:
                reply += bytes([IAC, DONT, opt])
            i += 3
        elif cmd == SB:
            end = buf.find(bytes([IAC, SE]), i + 2)
            i = len(buf) if end < 0 else end + 2
        else:
            i += 2
    return bytes(out)


async def http_reply(writer, status, body, ctype="text/plain; charset=utf-8"):
    data = body.encode("utf-8")
    writer.write(f"HTTP/1.1 {status}\r\nContent-Type: {ctype}\r\nContent-Length: {len(data)}\r\nConnection: close\r\n\r\n".encode() + data)
    try:
        await writer.drain()
    finally:
        writer.close()


async def check_custom(host, port):
    """Noeud ajoute par l'utilisateur : port de cluster et adresse publique uniquement."""
    try:
        port = int(port)
    except ValueError:
        return None
    if not (port == 23 or 1024 <= port <= 65535):
        return None
    if not host or len(host) > 253 or not all(c.isalnum() or c in ".-" for c in host):
        return None
    try:
        infos = await asyncio.get_running_loop().getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except Exception:
        return None
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if not ip.is_global:
            return None
    return (host, port)


def update_key_ok(given):
    """Vrai si la cle envoyee par la page est celle du sysop (fichier UPDATE_KEY_FILE)."""
    try:
        with open(UPDATE_KEY_FILE) as f:
            want = f.read().strip()
    except OSError:
        return None   # pas de cle sur le serveur
    return bool(want) and hmac.compare_digest(want.encode(), (given or "").strip().encode())


async def handle_update(method, writer, headers=None, query=""):
    """La page demande une mise a jour : on depose un fichier que systemd (ccuser-update.path) surveille.
    Reserve au sysop : en-tete X-Update-Key = contenu de /etc/ccuser/update.key."""
    global _last_update
    if method != "POST":
        await http_reply(writer, "405 Method Not Allowed", "POST attendu")
        return
    ok = update_key_ok((headers or {}).get("x-update-key", ""))
    if ok is None:
        await http_reply(writer, "503 Service Unavailable", "No sysop key on the server (/etc/ccuser/update.key).")
        return
    if not ok:
        log.info("mise a jour refusee : cle sysop absente ou fausse")
        await http_reply(writer, "403 Forbidden", "Wrong or missing sysop key.")
        return
    if "check=1" in (query or ""):
        await http_reply(writer, "200 OK", json.dumps({"ok": True}), "application/json")
        return
    if time.time() - _last_update < 120:
        await http_reply(writer, "429 Too Many Requests", "Mise a jour deja demandee, patientez 2 minutes.")
        return
    try:
        with open(UPDATE_FLAG, "w") as f:
            f.write(str(int(time.time())))
    except OSError as e:
        await http_reply(writer, "503 Service Unavailable", "Mise a jour automatique non installee sur le serveur (" + str(e) + ").")
        return
    _last_update = time.time()
    log.info("mise a jour demandee depuis la page")
    await http_reply(writer, "202 Accepted", json.dumps({"ok": True}), "application/json")


async def handle(reader, writer):
    global clients
    peer = writer.get_extra_info("peername")
    try:
        head = await asyncio.wait_for(reader.readuntil(b"\r\n\r\n"), 10)
    except Exception:
        writer.close()
        return
    lines = head.decode("latin-1").split("\r\n")
    try:
        method, target, _ = lines[0].split(" ", 2)
    except ValueError:
        writer.close()
        return
    headers = {}
    for ln in lines[1:]:
        if ":" in ln:
            k, v = ln.split(":", 1)
            headers[k.strip().lower()] = v.strip()
    real_ip = headers.get("x-real-ip", peer[0] if peer else "?")
    key = headers.get("sec-websocket-key")
    path = urllib.parse.urlsplit(target).path
    if path.startswith("/ccws-update"):
        await handle_update(method, writer, headers, urllib.parse.urlsplit(target).query)
        return
    if method != "GET" or headers.get("upgrade", "").lower() != "websocket" or not key:
        await http_reply(writer, "400 Bad Request", "")
        return
    qs = urllib.parse.parse_qs(urllib.parse.urlsplit(target).query)
    node = (qs.get("node") or ["OP0P"])[0].upper()
    host_q = (qs.get("host") or [""])[0].strip()
    port_q = (qs.get("port") or [""])[0].strip()
    target_hp = None
    if node in NODES and (not host_q or (host_q.lower(), int(port_q or 0)) == (NODES[node][0].lower(), NODES[node][1])):
        target_hp = NODES[node]
    elif host_q and ALLOW_CUSTOM:
        target_hp = await check_custom(host_q, port_q)
    if not target_hp or clients >= MAX_CLIENTS:
        await http_reply(writer, "404 Not Found" if not target_hp else "503 Service Unavailable", "")
        return

    accept = base64.b64encode(hashlib.sha1((key + WS_GUID).encode()).digest()).decode()
    writer.write(
        (
            "HTTP/1.1 101 Switching Protocols\r\n"
            "Upgrade: websocket\r\nConnection: Upgrade\r\n"
            f"Sec-WebSocket-Accept: {accept}\r\n\r\n"
        ).encode()
    )
    await writer.drain()

    clients += 1
    host, port = target_hp
    log.info("%s -> %s (%s:%d) [%d client(s)]", real_ip, node, host, port, clients)
    t_reader = t_writer = None
    try:
        try:
            t_reader, t_writer = await asyncio.wait_for(asyncio.open_connection(host, port), 15)
        except Exception as e:
            await ws_send(writer, f"#BRIDGE ERROR connexion a {node} impossible ({e})\r\n")
            return
        await ws_send(writer, f"#BRIDGE CONNECTED {node}\r\n")

        async def tcp_to_ws():
            while True:
                data = await t_reader.read(4096)
                if not data:
                    await ws_send(writer, f"#BRIDGE CLOSED {node}\r\n")
                    return
                reply = bytearray()
                clean = strip_telnet(data, reply)
                if reply:
                    t_writer.write(bytes(reply))
                    await t_writer.drain()
                if clean:
                    try:
                        txt = clean.decode("utf-8")
                    except UnicodeDecodeError:
                        txt = clean.decode("cp1252", errors="replace")   # CC Cluster (Windows)
                    await ws_send(writer, txt)

        async def ws_to_tcp():
            while True:
                op, data = await ws_recv(reader)
                if op == 0x8:  # close
                    try:
                        await ws_send(writer, data[:2], opcode=0x8)
                    except Exception:
                        pass
                    return
                if op == 0x9:  # ping -> pong
                    await ws_send(writer, data, opcode=0xA)
                    continue
                if op in (0x1, 0x2):
                    t_writer.write(data)
                    await t_writer.drain()

        async def keepalive():
            while True:
                await asyncio.sleep(30)
                await ws_send(writer, b"", opcode=0x9)

        tasks = [asyncio.create_task(c()) for c in (tcp_to_ws, ws_to_tcp, keepalive)]
        done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        for t in pending:
            t.cancel()
        for t in done:
            if t.exception() and not isinstance(
                t.exception(), (asyncio.IncompleteReadError, ConnectionError, WsClosed)
            ):
                log.warning("%s: %r", real_ip, t.exception())
    except (asyncio.IncompleteReadError, ConnectionError, WsClosed):
        pass
    finally:
        clients -= 1
        log.info("%s <- %s ferme [%d client(s)]", real_ip, node, clients)
        for w in (t_writer, writer):
            if w:
                try:
                    w.close()
                except Exception:
                    pass


async def main():
    server = await asyncio.start_server(handle, LISTEN_HOST, LISTEN_PORT)
    log.info("cc-ws-bridge a l'ecoute sur %s:%d, noeuds : %s", LISTEN_HOST, LISTEN_PORT, ", ".join(NODES))
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    asyncio.run(main())
