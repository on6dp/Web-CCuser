#!/usr/bin/env python3
"""ccuser-dxped : DXpéditions annoncées (flux RSS NG3K ADXO) -> /var/www/ccuser/data/dxped.json

Lu par le bandeau « Actualités DX » (dxticker.js) de CC User Web, de cluster.op0p.be et de dx.op0p.be.
Lancé par /etc/cron.d/ccuser-dxped (4 fois par jour) et une fois par ccuser-update.
Garde les opérations en cours et celles qui commencent dans les 60 jours, triées par date de début.
"""
import datetime as dt
import json
import os
import re
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET

URL = 'https://www.ng3k.com/adxo.xml'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/var/www/ccuser/data/dxped.json'
AHEAD = 60
MON = {m: i + 1 for i, m in enumerate(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])}
# « Nov 28, 2026-Jan 31, 2027 », « Oct 25-Dec 20, 2026 », « Dec 6-15, 2026 », « Dec 8, 2026 »
RX = re.compile(r'^(?P<m1>[A-Z][a-z]{2})[a-z]*\.? (?P<d1>\d{1,2})(?:, (?P<y1>\d{4}))?'
                r'(?:\s*-\s*(?:(?P<m2>[A-Z][a-z]{2})[a-z]*\.? )?(?P<d2>\d{1,2}))?, (?P<y2>\d{4})$')


def dates(s):
    m = RX.match(s.strip())
    if not m or m['m1'] not in MON or (m['m2'] and m['m2'] not in MON):
        return None
    y2 = int(m['y2']); m1 = MON[m['m1']]; d1 = int(m['d1'])
    m2 = MON[m['m2']] if m['m2'] else m1
    d2 = int(m['d2']) if m['d2'] else d1
    y1 = int(m['y1']) if m['y1'] else (y2 - 1 if (m1, d1) > (m2, d2) else y2)
    try:
        a, b = dt.date(y1, m1, d1), dt.date(y2, m2, d2)
    except ValueError:
        return None
    return (a, b) if b >= a else None


def parse(xml):
    items = []
    for it in ET.fromstring(xml).iter('item'):
        title = (it.findtext('title') or '').strip()
        parts = [p.strip() for p in title.split('--')]
        if len(parts) < 2 or ':' not in parts[0]:
            continue
        country, when = parts[0].split(':', 1)
        d = dates(when)
        call = parts[1].split()[0].upper() if parts[1] else ''
        if not d or not re.fullmatch(r'[A-Z0-9/]{3,15}', call):
            continue
        qsl = ''
        for p in parts[2:]:
            if p.lower().startswith('qsl via:'):
                qsl = p.split(':', 1)[1].strip()
        info = re.sub(r'\s+', ' ', it.findtext('description') or '').strip()
        info = re.sub(r'^Source:.*?--\s*', '', info)[:240]
        link = (it.findtext('link') or '').strip()
        items.append({'call': call, 'country': country.strip(), 'start': d[0].isoformat(), 'end': d[1].isoformat(),
                      'qsl': qsl, 'info': info, 'url': link if link.startswith('https://') else ''})
    return items


def main():
    req = urllib.request.Request(URL, headers={'User-Agent': 'CCUserWeb/1.0 (ON6DP; dxpeditions ticker)'})
    with urllib.request.urlopen(req, timeout=60) as r:
        xml = r.read()
    today = dt.datetime.now(dt.timezone.utc).date()
    keep = [i for i in parse(xml)
            if dt.date.fromisoformat(i['end']) >= today and dt.date.fromisoformat(i['start']) <= today + dt.timedelta(days=AHEAD)]
    keep.sort(key=lambda i: (i['start'], i['call']))
    if not keep:
        sys.exit('ccuser-dxped: aucune DXpédition lue, fichier non modifié')
    doc = {'generated': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'source': 'NG3K ADXO',
           'source_url': 'https://www.ng3k.com/Misc/adxo.html', 'items': keep}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(OUT), prefix='.dxped')
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, separators=(',', ':'))
    os.chmod(tmp, 0o644)
    os.replace(tmp, OUT)
    print('ccuser-dxped: %d DXpéditions -> %s' % (len(keep), OUT))


if __name__ == '__main__':
    main()
