#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ccuser-nodes.py — transforme la page https://www.dxcluster.info/telnet/index.php
en liste de nœuds DX cluster pour CC User Web (data/nodes.json).

Utilisation : python3 ccuser-nodes.py page.html nodes.json
Appelé chaque semaine par ccuser-lists. En cas de doute (page changée, liste trop courte),
il sort en erreur et l'ancienne liste est gardée.

Format de sortie : {"date": "...", "source": "...", "countries": {pfx: nom}, "nodes": [[call, host, port, pfx, lieu, locator, logiciel, rbn, port_absent, port_ok], ...]}
"""
import html, json, re, sys, time

SOFT = r"\b(AK1A|AR-?Cluster|CC ?Cluster|CLX|DX ?Spider|DxNet|WinCluster|OTHER)\b"
GRID = re.compile(r"\b([A-R]{2}\d{2}(?:[a-x]{2})?)\b", re.I)
HEADER = re.compile(r"^([0-9A-Z]{1,4}(?:/[0-9A-Z]+)?) - ([A-Z][^\n]{1,50})$")
TELNET = re.compile(r'<a\b[^>]*href\s*=\s*["\']telnet://([^"\'>\s]+)["\'][^>]*>(.*?)</a>', re.I | re.S)

def text_lines(fragment):
    """HTML -> lignes de texte (une par cellule / saut de ligne)."""
    t = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", fragment)
    t = re.sub(r"(?i)<br\s*/?>|</?(td|th|tr|p|div|li|table|tbody|thead)\b[^>]*>", "\n", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t).replace("\xa0", " ")
    return [re.sub(r"[ \t]+", " ", l).strip() for l in t.split("\n") if l.strip()]

def parse(page):
    nodes, countries, seen = [], {}, set()
    links = list(TELNET.finditer(page))
    pfx = ""
    # en-tête de pays situé avant le premier nœud
    if links:
        for l in text_lines(page[:links[0].start()]):
            m = HEADER.match(l)
            if m:
                pfx = m.group(1); countries[pfx] = m.group(2).strip()
    for i, m in enumerate(links):
        end = links[i + 1].start() if i + 1 < len(links) else len(page)
        target, label = m.group(1), m.group(2)
        call_txt = " ".join(text_lines(label))
        rbn = 1 if "+RBN" in call_txt.upper() else 0
        call = re.sub(r"\(.*?\)", "", call_txt).strip().upper()
        target = target.strip().rstrip("/")
        hm = re.match(r"^\[?([^\]]+?)\]?(?::(\d{1,5}))?$", target)
        if not call or not hm:
            continue
        host, port = hm.group(1).lower(), hm.group(2)
        noport = 0 if port else 1
        port = int(port) if port else 23
        lines = text_lines(page[m.end():end])
        # les en-têtes de pays en fin de bloc appartiennent aux nœuds suivants
        next_pfx = None
        while lines and HEADER.match(lines[-1]):
            hm2 = HEADER.match(lines.pop())
            next_pfx = next_pfx or (hm2.group(1), hm2.group(2).strip())
        blob = "\n".join(lines)
        if "+RBN" in blob[:20].upper():
            rbn = 1
        g = GRID.search(blob)
        grid = (g.group(1)[:4].upper() + g.group(1)[4:].lower()) if g else ""
        loc = ""
        lines_nh = [l for l in lines if host not in l.lower()] or lines
        for l in lines:
            l2 = l.replace(host, "").replace(":%d" % port, "").replace("(+RBN)", "").strip(" :\t")
            if grid and grid.lower() in l2.lower():
                l2 = re.sub(re.escape(grid), "", l2, flags=re.I).strip(" ,")
                if l2:
                    loc = l2
                break
            if l2 and not re.search(SOFT, l2, re.I) and l2.lower() not in ("web",):
                loc = l2
                break
        sw = ""
        for l in lines_nh:
            if re.search(SOFT, l, re.I):
                sw = l[re.search(SOFT, l, re.I).start():][:40].strip()
                break
        key = (call, host, port)
        if key not in seen:
            seen.add(key)
            ok = 1 if (port == 23 or port >= 1024) else 0
            nodes.append([call, host, port, pfx, loc[:60], grid, sw, rbn, noport, ok])
        if next_pfx:
            pfx = next_pfx[0]; countries[pfx] = next_pfx[1]
    nodes.sort(key=lambda n: n[0])
    return nodes, countries

def main():
    if len(sys.argv) != 3:
        print(__doc__); sys.exit(2)
    page = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    nodes, countries = parse(page)
    if len(nodes) < 300:
        print("ccuser-nodes: seulement %d nœuds trouvés, liste gardée telle quelle" % len(nodes), file=sys.stderr)
        sys.exit(1)
    out = {"date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "source": "https://www.dxcluster.info/telnet/index.php",
           "countries": countries, "nodes": nodes}
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print("ccuser-nodes: %d nœuds, %d pays" % (len(nodes), len(countries)))

if __name__ == "__main__":
    main()
