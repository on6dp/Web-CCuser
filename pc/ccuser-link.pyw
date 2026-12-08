#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
CC User Web Link — petit relais à lancer sur le PC du shack (Windows, Linux, Mac).

La page CC User Web (dans Chrome) ne peut pas parler directement aux programmes du PC.
Quand on clique sur la fréquence d'un spot, la page envoie le spot à ce programme
(http://127.0.0.1:52100), qui le transmet au logiciel de log par UDP au format WSJT-X
(« Status », port 2237 par défaut) : Swisslog, Log4OM, HRD Logbook, N1MM+, GridTracker…
remplissent alors l'indicatif, le mode et le locator comme si WSJT-X les envoyait.

Python 3.8 ou plus récent, sans module à installer.
Windows   :  double-clic sur ccuser-link.pyw -> petite fenêtre « Installer / Désinstaller ».
             L'installation copie le programme dans %LOCALAPPDATA%\CCUserLink et le fait démarrer
             avec Windows par le dossier « Démarrage » (pas de .bat, pas de Registre).
Autres    :  python3 ccuser-link.pyw   (Ctrl+C pour arrêter)
"""
import configparser, json, os, re, socket, struct, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "1.6"
HERE = os.path.dirname(os.path.abspath(__file__))
INI = os.path.join(HERE, "ccuser-link.ini")

DEFAULTS = {
    "http_port": "52100",                       # port local écouté pour la page
    "allowed_origins": "https://cluster.op0p.be",  # sites autorisés à envoyer des spots (séparés par des virgules)
    "udp_targets": "127.0.0.1:2237",            # où envoyer (séparés par des virgules), ex. 127.0.0.1:2237,127.0.0.1:2333
    "wsjtx_id": "WSJT-X",                       # nom d'instance annoncé (Swisslog attend en général « WSJT-X »)
    "my_call": "",                              # facultatif : votre indicatif (champ DE call)
    "my_grid": "",                              # facultatif : votre locator (champ DE grid)
    "heartbeat": "15",                          # secondes entre deux « Heartbeat » WSJT-X (0 = jamais)
    "cluster_port": "7310",                     # mini DX cluster telnet local pour les logiciels de log (0 = arrêté)
}

def save_config(cfg):
    cp = configparser.ConfigParser()
    cp["link"] = {
        "http_port": str(cfg["http_port"]), "allowed_origins": ", ".join(cfg["origins"]),
        "udp_targets": ", ".join("%s:%d" % t for t in cfg["targets"]), "wsjtx_id": cfg["id"],
        "my_call": cfg["my_call"], "my_grid": cfg["my_grid"], "heartbeat": str(cfg["heartbeat"]),
        "cluster_port": str(cfg.get("cluster_port", 7310)),
    }
    with open(INI, "w", encoding="utf-8") as f:
        f.write("; Reglages de CC User Web Link (modifiables depuis l'onglet LogLink de la page)\n")
        cp.write(f)

def parse_targets(text):
    out = []
    for t in filter(None, (x.strip() for x in str(text).split(","))):
        h, _, p = t.rpartition(":")
        h = (h or "127.0.0.1").strip()
        p = int(p)
        if not (1 <= p <= 65535) or not re.match(r"^[A-Za-z0-9.\-]+$", h):
            raise ValueError("adresse invalide : " + t)
        out.append((h, p))
    if not out or len(out) > 5:
        raise ValueError("de 1 à 5 cibles")
    return out

def load_config():
    cp = configparser.ConfigParser()
    cp["link"] = DEFAULTS
    if os.path.exists(INI):
        cp.read(INI, encoding="utf-8")
    else:
        with open(INI, "w", encoding="utf-8") as f:
            f.write("; Reglages de CC User Web Link — modifiez puis relancez le programme\n")
            cp.write(f)
    c = cp["link"]
    targets = []
    for t in filter(None, (x.strip() for x in c.get("udp_targets").split(","))):
        h, _, p = t.rpartition(":")
        targets.append((h or "127.0.0.1", int(p)))
    return {
        "http_port": c.getint("http_port"),
        "origins": [o.strip().rstrip("/") for o in c.get("allowed_origins").split(",") if o.strip()],
        "targets": targets,
        "id": c.get("wsjtx_id") or "WSJT-X",
        "my_call": c.get("my_call").strip().upper(),
        "my_grid": c.get("my_grid").strip().upper(),
        "heartbeat": c.getint("heartbeat"),
        "cluster_port": c.getint("cluster_port") if c.get("cluster_port", "").strip() else 7310,
    }

# ---------------- protocole UDP de WSJT-X (QDataStream, gros-boutiste) ----------------
MAGIC, SCHEMA = 0xADBCCBDA, 2

def q_str(s):
    b = (s or "").encode("utf-8")
    return struct.pack(">I", len(b)) + b

def q_bool(v):
    return struct.pack(">?", bool(v))

def wsjtx_heartbeat(ident):
    return struct.pack(">III", MAGIC, SCHEMA, 0) + q_str(ident) + struct.pack(">I", 3) + q_str("2.6.1") + q_str("ccuser")

def wsjtx_status(ident, freq_hz, mode, dx_call, dx_grid, de_call, de_grid):
    m = struct.pack(">III", MAGIC, SCHEMA, 1) + q_str(ident)
    m += struct.pack(">Q", int(freq_hz))          # Dial Frequency (Hz)
    m += q_str(mode)                               # Mode
    m += q_str(dx_call)                            # DX call
    m += q_str("")                                 # Report
    m += q_str(mode)                               # Tx Mode
    m += q_bool(False) + q_bool(False) + q_bool(False)   # Tx Enabled, Transmitting, Decoding
    m += struct.pack(">II", 1500, 1500)            # Rx DF, Tx DF
    m += q_str(de_call) + q_str(de_grid) + q_str(dx_grid)
    m += q_bool(False)                             # Tx Watchdog
    m += q_str("")                                 # Sub-mode
    m += q_bool(False)                             # Fast mode
    m += struct.pack(">B", 0)                      # Special operation mode
    m += struct.pack(">II", 0xFFFFFFFF, 0xFFFFFFFF)  # Frequency tolerance, T/R period (non utilisés)
    m += q_str("") + q_str("")                     # Configuration name, Tx message
    return m

# Mode de la page -> nom de mode « à la WSJT-X / ADIF » attendu par les logiciels de log
MODE_MAP = {"SSB": "SSB", "LSB": "SSB", "USB": "SSB", "CW": "CW", "CW-R": "CW", "RTTY": "RTTY", "RTTY-L": "RTTY", "RTTY-U": "RTTY",
            "AM": "AM", "FM": "FM", "DIG": "", "DATA-U": "", "DATA-L": ""}

def log_mode(m):
    m = (m or "").upper().strip()
    return MODE_MAP.get(m, m)

class LocalCluster:
    """Mini DX cluster telnet sur 127.0.0.1 : les logiciels de log (HRD, Logger32, DX4WIN, N1MM+,
    SpotCollector de DXLab, OpsLog…) s'y connectent comme à un vrai cluster ; chaque spot cliqué
    dans la page y arrive comme une ligne « DX de … » qu'il suffit de cliquer dans leur fenêtre cluster."""
    def __init__(self, cfg):
        self.cfg, self.clients, self.lock, self.srv, self.port = cfg, [], threading.Lock(), None, 0

    def start(self, port):
        self.stop()
        if not port:
            return
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(("127.0.0.1", port)); s.listen(8)
        except OSError as e:
            print("  ! mini cluster : port %d indisponible (%s)" % (port, e)); return
        self.srv, self.port = s, port
        threading.Thread(target=self.accept_loop, args=(s,), daemon=True).start()
        print("  mini cluster    : telnet 127.0.0.1:%d" % port)

    def stop(self):
        if self.srv:
            try: self.srv.close()
            except OSError: pass
        self.srv, self.port = None, 0
        with self.lock:
            for c in self.clients:
                try: c.close()
                except OSError: pass
            self.clients = []

    def accept_loop(self, srv):
        while self.srv is srv:
            try:
                c, addr = srv.accept()
            except OSError:
                return
            threading.Thread(target=self.client, args=(c,), daemon=True).start()

    def prompt(self, who):
        return "%s de CCUSERWEB %sZ >\r\n" % (who, time.strftime("%H%M", time.gmtime()))

    def client(self, c):
        who = "?"
        try:
            c.sendall(b"CC User Web Link - local DX spot feed\r\nPlease enter your call: ")
            buf = b""
            while True:
                data = c.recv(1024)
                if not data:
                    break
                buf += data.replace(b"\xff", b"")
                while b"\n" in buf or b"\r" in buf:
                    i = min(x for x in (buf.find(b"\n"), buf.find(b"\r")) if x >= 0)
                    line, buf = buf[:i].decode("latin-1").strip(), buf[i + 1:]
                    if not line:
                        continue
                    if who == "?":
                        who = re.sub(r"[^A-Za-z0-9/\-]", "", line).upper()[:12] or "USER"
                        c.sendall(("Hello %s, spots clicked in CC User Web will appear here.\r\n" % who).encode() + self.prompt(who).encode())
                        with self.lock:
                            self.clients.append(c)
                        print("%s  mini cluster : %s connecté" % (time.strftime("%H:%M:%S"), who))
                    elif line.lower() in ("bye", "quit", "b", "q"):
                        c.sendall(b"73\r\n"); raise ConnectionError
                    else:
                        c.sendall(self.prompt(who).encode())   # commandes (set/…, sh/dx…) : on répond juste par l'invite
        except (OSError, ConnectionError):
            pass
        finally:
            with self.lock:
                if c in self.clients:
                    self.clients.remove(c)
            try: c.close()
            except OSError: pass

    def spot(self, call, khz, comment, spotter):
        line = "DX de %-10s%8.1f  %-13s%-30s %sZ\r\n" % ((spotter or "CCUSERWEB")[:9] + ":", khz, call[:13], comment[:30], time.strftime("%H%M", time.gmtime()))
        dead = []
        with self.lock:
            for c in self.clients:
                try: c.sendall(line.encode("latin-1", "replace"))
                except OSError: dead.append(c)
            for c in dead:
                self.clients.remove(c)
            return len(self.clients)

class Link:
    def __init__(self, cfg):
        self.cfg = cfg
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.last = None
        self.sent = 0
        self.cluster = LocalCluster(cfg)

    def send(self, data):
        for t in self.cfg["targets"]:
            try:
                self.sock.sendto(data, t)
            except OSError as e:
                print("  ! envoi UDP vers %s:%d impossible : %s" % (t[0], t[1], e))

    def heartbeat_loop(self):
        while self.cfg["heartbeat"] > 0:
            self.send(wsjtx_heartbeat(self.cfg["id"]))
            time.sleep(self.cfg["heartbeat"])

    def spot(self, d):
        call = str(d.get("call") or "").upper().strip()
        if not call:
            raise ValueError("indicatif manquant")
        khz = float(d.get("freq") or 0)
        mode = log_mode(d.get("mode"))
        grid = str(d.get("grid") or "").upper().strip()[:6]
        self.send(wsjtx_heartbeat(self.cfg["id"]))
        self.send(wsjtx_status(self.cfg["id"], round(khz * 1000), mode, call, grid, self.cfg["my_call"], self.cfg["my_grid"]))
        comment = " ".join(x for x in (mode, grid, str(d.get("comment") or "")[:20]) if x)
        self.cluster.spot(call, khz, comment, self.cfg["my_call"])
        self.last = d
        self.sent += 1
        extra = "  CQ %s  ITU %s" % (d.get("cq") or "-", d.get("itu") or "-")
        print("%s  %-12s %10.1f kHz  %-5s %-6s%s" % (time.strftime("%H:%M:%S"), call, khz, mode, grid, extra))

def make_handler(link):
    cfg = link.cfg

    class H(BaseHTTPRequestHandler):
        server_version = "ccuser-link/" + VERSION

        def log_message(self, *a):
            pass

        def cors(self):
            origin = (self.headers.get("Origin") or "").rstrip("/")
            ok = origin in cfg["origins"] or "*" in cfg["origins"]
            if ok:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Vary", "Origin")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
                self.send_header("Access-Control-Allow-Private-Network", "true")   # Chrome : accès au PC depuis un site https
            return ok or not origin

        def reply(self, code, obj):
            body = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            allowed = self.cors()
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return allowed

        def do_OPTIONS(self):
            self.send_response(204)
            self.cors()
            self.send_header("Content-Length", "0")
            self.end_headers()

        def do_GET(self):
            if self.path.split("?")[0] in ("/", "/ping"):
                self.reply(200, {"ok": True, "app": "ccuser-link", "version": VERSION,
                                 "targets": ["%s:%d" % t for t in cfg["targets"]], "id": cfg["id"],
                                 "my_call": cfg["my_call"], "my_grid": cfg["my_grid"], "sent": link.sent,
                                 "cluster_port": link.cluster.port, "cluster_clients": len(link.cluster.clients)})
            else:
                self.reply(404, {"ok": False})

        def do_POST(self):
            origin = (self.headers.get("Origin") or "").rstrip("/")
            if self.path.split("?")[0] == "/quit":
                if origin or self.client_address[0] != "127.0.0.1":
                    return self.reply(403, {"ok": False})
                self.reply(200, {"ok": True, "bye": True})
                print("%s  arrêt demandé" % time.strftime("%H:%M:%S"))
                threading.Thread(target=link.server.shutdown, daemon=True).start()
                return
            if origin and origin not in cfg["origins"] and "*" not in cfg["origins"]:
                print("  ! refusé : site non autorisé %s (voir allowed_origins dans ccuser-link.ini)" % origin)
                return self.reply(403, {"ok": False, "error": "origin not allowed"})
            if self.path.split("?")[0] == "/config":   # réglages envoyés par l'onglet LogLink
                try:
                    n = min(int(self.headers.get("Content-Length") or 0), 4096)
                    d = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
                    if "udp_targets" in d:
                        cfg["targets"] = parse_targets(d["udp_targets"])
                    if "cluster_port" in d:
                        cp = int(d["cluster_port"] or 0)
                        if cp and not (1024 <= cp <= 65535):
                            raise ValueError("port du mini cluster : 1024 à 65535, ou 0")
                        if cp != cfg.get("cluster_port"):
                            cfg["cluster_port"] = cp
                            link.cluster.start(cp)
                    for k, ck in (("wsjtx_id", "id"), ("my_call", "my_call"), ("my_grid", "my_grid")):
                        if k in d:
                            v = str(d[k]).strip()[:20]
                            if not re.match(r"^[A-Za-z0-9/ \-]*$", v):
                                raise ValueError("valeur invalide : " + k)
                            cfg[ck] = v.upper() if k != "wsjtx_id" else (v or "WSJT-X")
                    save_config(cfg)
                    print("%s  réglages : UDP %s, instance « %s »" % (time.strftime("%H:%M:%S"), ", ".join("%s:%d" % t for t in cfg["targets"]), cfg["id"]))
                    return self.reply(200, {"ok": True, "targets": ["%s:%d" % t for t in cfg["targets"]]})
                except Exception as e:
                    return self.reply(400, {"ok": False, "error": str(e)})
            if self.path.split("?")[0] != "/spot":
                return self.reply(404, {"ok": False})
            try:
                n = min(int(self.headers.get("Content-Length") or 0), 8192)
                d = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
                link.spot(d)
                self.reply(200, {"ok": True})
            except Exception as e:
                self.reply(400, {"ok": False, "error": str(e)})
    return H

def quiet_mode():
    """Sans fenêtre (option --background, ou lancé par pythonw) : les messages vont dans ccuser-link.log, à côté du script."""
    if "--background" in sys.argv and os.name == "nt":
        try:   # se détacher de la console : la fenêtre se ferme, le programme continue en arrière-plan
            import ctypes
            ctypes.windll.kernel32.FreeConsole()
        except Exception:
            pass
        sys.stdout = sys.stderr = None
    if sys.stdout is None or sys.stderr is None:
        log = os.path.join(HERE, "ccuser-link.log")
        try:
            if os.path.getsize(log) > 300000:
                os.replace(log, log + ".old")
        except OSError:
            pass
        sys.stdout = sys.stderr = open(log, "a", encoding="utf-8", buffering=1)
        print("\n===== %s =====" % time.strftime("%Y-%m-%d %H:%M:%S"))
        return True
    return False

# ---------------- installation / désinstallation sous Windows (double-clic) ----------------
APP_DIR = os.path.join(os.environ.get("LOCALAPPDATA", HERE), "CCUserLink")
STARTUP = os.path.join(os.environ.get("APPDATA", HERE), "Microsoft", "Windows", "Start Menu", "Programs", "Startup")
LAUNCHER = os.path.join(STARTUP, "CC User Web Link.pyw")
LAUNCHER_CODE = ("# Lance CC User Web Link au démarrage de Windows (voir %LOCALAPPDATA%\\CCUserLink)\n"
                 "import os, runpy\n"
                 "runpy.run_path(os.path.join(os.environ['LOCALAPPDATA'], 'CCUserLink', 'ccuser-link.pyw'), run_name='__main__')\n")

# Textes de la petite fenêtre, dans la langue de Windows (fr, nl, de, sinon en)
TXT = {
    "en": {"intro": "CC User Web Link passes the spot clicked in CC User Web on to your logging program.",
           "inst": "Status: installed, ", "notinst": "Status: not installed yet, ", "run": "running (version %s).", "stopped": "stopped.",
           "b_install": "Install / update", "b_stop": "Stop", "b_uninstall": "Uninstall", "b_close": "Close",
           "ok_install": "CC User Web Link %s is installed and runs in the background.\n\nIt will start by itself at each Windows log-on.\nYou can close this message and go back to the LogLink tab of the page.",
           "slow": "Installed, but it does not answer yet.\nSee the log: %s",
           "ok_uninstall": "CC User Web Link is stopped and will no longer start with Windows.",
           "ok_stop": "CC User Web Link is stopped (it will start again at the next Windows log-on).", "not_running": "It was not running."},
    "fr": {"intro": "CC User Web Link passe le spot cliqué dans CC User Web à votre logiciel de log.",
           "inst": "État : installé, ", "notinst": "État : pas encore installé, ", "run": "en marche (version %s).", "stopped": "arrêté.",
           "b_install": "Installer / mettre à jour", "b_stop": "Arrêter", "b_uninstall": "Désinstaller", "b_close": "Fermer",
           "ok_install": "CC User Web Link %s est installé et tourne en arrière-plan.\n\nIl démarrera tout seul à chaque ouverture de session Windows.\nVous pouvez fermer ce message et revenir à l'onglet LogLink de la page.",
           "slow": "Installé, mais il ne répond pas encore.\nVoir le journal : %s",
           "ok_uninstall": "CC User Web Link est arrêté et ne démarrera plus avec Windows.",
           "ok_stop": "CC User Web Link est arrêté (il redémarrera à la prochaine session Windows).", "not_running": "Il ne tournait pas."},
    "nl": {"intro": "CC User Web Link geeft de in CC User Web aangeklikte spot door aan uw logprogramma.",
           "inst": "Status: geïnstalleerd, ", "notinst": "Status: nog niet geïnstalleerd, ", "run": "actief (versie %s).", "stopped": "gestopt.",
           "b_install": "Installeren / bijwerken", "b_stop": "Stoppen", "b_uninstall": "Verwijderen", "b_close": "Sluiten",
           "ok_install": "CC User Web Link %s is geïnstalleerd en draait op de achtergrond.\n\nHet start vanzelf bij elke aanmelding in Windows.\nU kunt dit bericht sluiten en terugkeren naar het tabblad LogLink van de pagina.",
           "slow": "Geïnstalleerd, maar het antwoordt nog niet.\nZie het logbestand: %s",
           "ok_uninstall": "CC User Web Link is gestopt en start niet meer met Windows.",
           "ok_stop": "CC User Web Link is gestopt (het start opnieuw bij de volgende aanmelding in Windows).", "not_running": "Het draaide niet."},
    "de": {"intro": "CC User Web Link gibt den in CC User Web angeklickten Spot an Ihr Logprogramm weiter.",
           "inst": "Status: installiert, ", "notinst": "Status: noch nicht installiert, ", "run": "läuft (Version %s).", "stopped": "gestoppt.",
           "b_install": "Installieren / aktualisieren", "b_stop": "Stoppen", "b_uninstall": "Deinstallieren", "b_close": "Schließen",
           "ok_install": "CC User Web Link %s ist installiert und läuft im Hintergrund.\n\nEs startet bei jeder Windows-Anmeldung von selbst.\nSie können diese Meldung schließen und zur Registerkarte LogLink der Seite zurückkehren.",
           "slow": "Installiert, antwortet aber noch nicht.\nSiehe Protokoll: %s",
           "ok_uninstall": "CC User Web Link ist gestoppt und startet nicht mehr mit Windows.",
           "ok_stop": "CC User Web Link ist gestoppt (es startet bei der nächsten Windows-Anmeldung wieder).", "not_running": "Es lief nicht."},
}

def lang():
    try:
        import ctypes
        primary = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF
        return {0x0C: "fr", 0x13: "nl", 0x07: "de"}.get(primary, "en")
    except Exception:
        import locale
        l = (locale.getlocale()[0] or "en")[:2].lower()
        return l if l in TXT else "en"

def T(key):
    return TXT.get(lang(), TXT["en"])[key]

def http(path, method="GET", timeout=2):
    import urllib.request
    try:
        req = urllib.request.Request("http://127.0.0.1:52100" + path, method=method, data=b"" if method == "POST" else None)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode() or "{}")
    except Exception:
        return None

def stop_running():
    if http("/quit", "POST"):
        for _ in range(20):
            time.sleep(0.2)
            if not http("/ping", timeout=0.5):
                return True
    return False

def remove_old_bat_install():
    """Nettoie l'ancienne installation par .bat (versions 1.1 à 1.4)."""
    try:
        import winreg
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE)
        try: winreg.DeleteValue(k, "CCUserLink")
        except OSError: pass
        winreg.CloseKey(k)
    except Exception:
        pass
    for f in ("ccuser-link.py", "arreter-ccuser-link.bat"):
        try: os.remove(os.path.join(APP_DIR, f))
        except OSError: pass

def start_installed():
    import subprocess
    pyw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    if not os.path.exists(pyw):
        pyw = sys.executable
    subprocess.Popen([pyw, os.path.join(APP_DIR, "ccuser-link.pyw")], cwd=APP_DIR,
                     creationflags=getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0), close_fds=True)

def do_install():
    import shutil
    os.makedirs(APP_DIR, exist_ok=True)
    stop_running()
    remove_old_bat_install()
    src = os.path.abspath(__file__)
    dst = os.path.join(APP_DIR, "ccuser-link.pyw")
    if os.path.normcase(src) != os.path.normcase(dst):
        shutil.copyfile(src, dst)
        old_ini = os.path.join(HERE, "ccuser-link.ini")
        if os.path.exists(old_ini) and not os.path.exists(os.path.join(APP_DIR, "ccuser-link.ini")):
            shutil.copyfile(old_ini, os.path.join(APP_DIR, "ccuser-link.ini"))
    os.makedirs(STARTUP, exist_ok=True)
    with open(LAUNCHER, "w", encoding="utf-8") as f:
        f.write(LAUNCHER_CODE)
    start_installed()
    for _ in range(25):
        time.sleep(0.2)
        p = http("/ping", timeout=0.5)
        if p:
            return T("ok_install") % p.get("version", "")
    return T("slow") % os.path.join(APP_DIR, "ccuser-link.log")

def do_uninstall():
    import shutil
    stop_running()
    remove_old_bat_install()
    try: os.remove(LAUNCHER)
    except OSError: pass
    shutil.rmtree(APP_DIR, ignore_errors=True)
    return T("ok_uninstall")

def windows_dialog():
    """Double-clic sur le fichier téléchargé : petite fenêtre Installer / Arrêter / Désinstaller."""
    import tkinter as tk
    from tkinter import messagebox
    root = tk.Tk(); root.title("CC User Web Link %s" % VERSION); root.resizable(False, False)
    running = http("/ping", timeout=0.5)
    installed = os.path.exists(LAUNCHER)
    msg = T("intro") + "\n\n"
    msg += (T("inst") if installed else T("notinst")) + (T("run") % running.get("version") if running else T("stopped"))
    tk.Label(root, text=msg, justify="left", wraplength=420, font=("Segoe UI", 10, "bold"), padx=16, pady=12).pack()
    bar = tk.Frame(root, padx=12, pady=10); bar.pack()
    def run(fn):
        root.config(cursor="watch"); root.update()
        res = fn(); root.config(cursor="")
        messagebox.showinfo("CC User Web Link", res); root.destroy()
    def stop():
        run(lambda: T("ok_stop") if stop_running() else T("not_running"))
    tk.Button(bar, text=T("b_install"), width=24, command=lambda: run(do_install), font=("Segoe UI", 10, "bold")).grid(row=0, column=0, padx=4)
    tk.Button(bar, text=T("b_stop"), width=10, command=stop).grid(row=0, column=1, padx=4)
    tk.Button(bar, text=T("b_uninstall"), width=14, command=lambda: run(do_uninstall)).grid(row=0, column=2, padx=4)
    tk.Button(bar, text=T("b_close"), width=10, command=root.destroy).grid(row=0, column=3, padx=4)
    root.mainloop()

def main():
    if os.name == "nt" and "--server" not in sys.argv:
        here = os.path.normcase(os.path.dirname(os.path.abspath(__file__)))
        if here != os.path.normcase(APP_DIR):   # fichier téléchargé : on propose d'installer
            return windows_dialog()
    quiet = quiet_mode()
    cfg = load_config()
    link = Link(cfg)
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", cfg["http_port"]), make_handler(link))
    except OSError as e:
        print("Impossible d'ouvrir le port %d : %s (programme déjà lancé ?)" % (cfg["http_port"], e))
        if not quiet and sys.stdin and sys.stdin.isatty():
            input("Entrée pour fermer…")
        sys.exit(1)
    print("CC User Web Link %s" % VERSION)
    print("  page autorisée : %s" % ", ".join(cfg["origins"]))
    print("  écoute          : http://127.0.0.1:%d" % cfg["http_port"])
    print("  envoi UDP WSJT-X: %s  (instance « %s »)" % (", ".join("%s:%d" % t for t in cfg["targets"]), cfg["id"]))
    print("  réglages        : %s" % INI)
    print("Fonctionne sans fenêtre (arreter-ccuser-link.bat pour l'arrêter).\n" if quiet else "Laissez cette fenêtre ouverte. Ctrl+C pour arrêter.\n")
    link.server = srv
    link.cluster.start(cfg.get("cluster_port", 7310))
    threading.Thread(target=link.heartbeat_loop, daemon=True).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt.")

if __name__ == "__main__":
    main()
