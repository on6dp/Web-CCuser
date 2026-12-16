# CC User Web

A web version of VE7CC's **CC User** DX-cluster client, by ON6DP — with transceiver control (Web Serial) and a link to your logging program.

*Version web du client DX cluster **CC User** de VE7CC, par ON6DP — avec pilotage du transceiver (Web Serial) et liaison vers le logiciel de log.*

Presentation page: https://cluster.op0p.be/ccuser/about.html (English · Français · Nederlands · Deutsch)

- **One click on a spot frequency** puts the TRX on that frequency and in the right mode (Yaesu, Icom), and can fill the QSO entry of your logging program.
- All CC User tabs: Settings, Country, State, Bands, Users, DX, WWV, Login, Ann, Wx, Mail, plus Talk, Alarms, Log, LogLink, Config.
- Several DX cluster nodes at the same time; LoTW / eQSL marks; cty.dat countries; alarms; ADIF export.

## Files

| File | Where it goes on the server |
|---|---|
| `index.html`, `version.json` | `/var/www/ccuser/` |
| `pc/` (CC User Web Link for the PC, help) | `/var/www/ccuser/pc/` |
| `site/` (presentation pages `about*.html`, `sitemap.xml`, `img/`; built by `tools/build-about.py`) | `/var/www/ccuser/` |
| `cc-ws-bridge.py`, `ccuser-nodes.py`, `ccuser-dxped.py` | `/opt/ccuser/` |
| `cc-ws-bridge.service`, `ccuser-update.path`, `ccuser-update.service` | `/etc/systemd/system/` |
| `ccuser-nginx.conf` | `/etc/nginx/snippets/` (included in the site's `server` block) |
| `ccuser-lists` | `/etc/cron.daily/` |
| `ccuser-dxped.cron` (DXpeditions for the « DX news » bar, `site/dxticker.js`; writes `/var/www/ccuser/data/dxped.json` every 3 h from the NG3K ADXO RSS feed) | `/etc/cron.d/ccuser-dxped` |
| `ccuser-update` | `/usr/local/sbin/` |

Installation (in French): see [LISEZMOI.md](LISEZMOI.md). Once installed, new versions are installed from the page: **Help > Update**.

User guide: in the page, **Help > Version 3 Help** — English, Français, Nederlands, Deutsch.
PC helper (CC User Web Link) instructions: `pc/README-PC.txt` (EN), `pc/LISEZMOI-PC.txt` (FR), `pc/LEESMIJ-PC.txt` (NL), `pc/LIESMICH-PC.txt` (DE).
The complete manual of the original CC User program, by Gary ZL2iFB: https://www.g4ifb.com/CC_User_Manual.pdf
