# CC User Web (usage perso ON6DP) — version 3

Page façon CC User : https://cluster.op0p.be/ccuser/
Page de présentation (pour Google et Facebook) : https://cluster.op0p.be/ccuser/about-fr.html (aussi about.html en anglais, about-nl.html, about-de.html), produite par `tools/build-about.py` dans le dossier `site/` ; sitemap : https://cluster.op0p.be/ccuser/sitemap.xml

## Mise à jour vers la version 3 (une seule fois, à la main)

Copiez `ccuser.tar.gz` avec WinSCP dans votre dossier personnel sur le VPS (89.117.57.161), puis dans PuTTY, une commande à la fois :

```bash
tar -xzf ~/ccuser.tar.gz -C /tmp
cp /tmp/ccuser/index.html /tmp/ccuser/version.json /var/www/ccuser/
cp /tmp/ccuser/cc-ws-bridge.py /opt/ccuser/
cp /tmp/ccuser/cc-ws-bridge.service /tmp/ccuser/ccuser-update.service /tmp/ccuser/ccuser-update.path /etc/systemd/system/
install -m 755 /tmp/ccuser/ccuser-update /usr/local/sbin/ccuser-update
install -m 755 /tmp/ccuser/ccuser-lists /etc/cron.daily/ccuser-lists
systemctl daemon-reload
systemctl restart cc-ws-bridge
systemctl enable --now ccuser-update.path
/etc/cron.daily/ccuser-lists; ls -l /var/www/ccuser/data/
```

La dernière ligne doit montrer `cty.dat`, `lotw.txt` et `eqsl.txt` (LoTW prend une ou deux minutes).
Puis Ctrl+F5 sur https://cluster.op0p.be/ccuser/

Ensuite, les versions suivantes s'installent depuis la page : menu **Help** > **Mettre à jour**
(le serveur télécharge la dernière version publiée sur github.com/on6dp/Web-CCuser et l'installe).

## Ce qu'il y a dans la page

| Onglet / bouton | Rôle |
|---|---|
| **OP0P, VE7CC-1, ON0DXC** (en haut) | Clic = connecter / déconnecter. Plusieurs nœuds en même temps, les spots sont fusionnés. Vert = connecté. |
| **WEB** | Spots de cluster.op0p.be sans relais (pas de skimmer). |
| Liste à gauche de la ligne de commande | Le nœud qui reçoit les commandes, Talk, Ann, Spot, Mail… |
| **Settings** | Indicatif, locator, un indicatif de connexion par nœud, nœuds à connecter au chargement, TRX, taille du texte, marques LoTW/eQSL. |
| **Country** | Masquer des continents du DX ou du **spotter** (ex. ne garder que les spots vus d'Europe), préfixes à garder ou masquer, zones CQ. |
| **State** | États US / provinces VE du DX et du spotter. |
| **Users** | Connectés (sh/users) et entrées / sorties en direct. |
| **DX** | Les spots. Clic sur la fréquence = TRX sur la fréquence + mode. Ctrl+clic = l'autre VFO. Clic droit = choisir le mode. |
| **WWV** | WWV et WCY en direct, boutons sh/wwv et sh/wcy. Résumé SFI / A / K dans le panneau de droite (rouge si K ≥ 4). |
| **Talk** | Messages talk reçus et envoyés. Alt+clic sur un indicatif = destinataire. |
| **Ann** | Annonces (locales ou à tout le réseau, avec confirmation). |
| **Wx** | Bulletins météo du cluster. |
| **Mail** | Liste (dir) et lecture des messages du nœud. |
| **Alarmes** | Import de votre log ADIF (export Swisslog) : couleur et son pour un nouveau pays, une nouvelle bande, un nouveau mode. Liste de veille (indicatifs avec *, =préfixe, bande). |
| **Log** | Carnet de QSO rempli depuis le spot sélectionné et le TRX ; export ADIF à importer dans Swisslog. |
| **Clear Sound** | Arrête le son d'une alarme. Le bouton **Alarm** à droite coupe / remet le son. |

Couleurs des lignes : rouge = nouveau pays, orange = nouvelle bande, jaune = nouveau mode, vert = veille.
Marques devant l'indicatif et le préfixe : `+` LoTW, `-` eQSL, `=` les deux (comme CC User).
En haut à droite : lever / coucher du soleil chez vous, et chez le DX de la ligne sélectionnée.

## Installation complète (nouvelle machine)

```bash
tar -xzf ~/ccuser.tar.gz -C /tmp
mkdir -p /opt/ccuser /var/www/ccuser
cp /tmp/ccuser/cc-ws-bridge.py /tmp/ccuser/ccuser-dxped.py /opt/ccuser/
cp /tmp/ccuser/index.html /tmp/ccuser/site/dxticker.js /var/www/ccuser/
install -m 644 /tmp/ccuser/ccuser-dxped.cron /etc/cron.d/ccuser-dxped
cp /tmp/ccuser/cc-ws-bridge.service /etc/systemd/system/
cp /tmp/ccuser/ccuser-nginx.conf /etc/nginx/snippets/
install -m 755 /tmp/ccuser/ccuser-lists /etc/cron.daily/ccuser-lists
systemctl daemon-reload
systemctl enable --now cc-ws-bridge
/etc/cron.daily/ccuser-lists
python3 /opt/ccuser/ccuser-dxped.py
```

Dans `/etc/nginx/sites-enabled/cluster.op0p.be`, bloc `listen 443`, juste après `server_name` :
`include snippets/ccuser-nginx.conf;` puis `nginx -t && systemctl reload nginx`.

## Bandeau « Actualités DX » (3.15)

Bandeau défilant des DXpéditions en cours et de celles qui commencent dans les 60 jours, sous la barre du haut.
`ccuser-dxped.py` lit le flux RSS de **NG3K ADXO** (calendrier de Bill Feidt, NG3K, cité dans le bandeau) toutes les 3 heures
(`/etc/cron.d/ccuser-dxped`) et écrit `/var/www/ccuser/data/dxped.json` ; `site/dxticker.js` l'affiche.
Le même script sert aux autres pages du serveur, en ajoutant avant `</head>` :

- cluster.op0p.be : `<script src="/ccuser/dxticker.js" defer></script>`
- dx.op0p.be : `<script src="https://cluster.op0p.be/ccuser/dxticker.js" defer></script>` (le JSON est servi avec `Access-Control-Allow-Origin: *`)

Attributs facultatifs : `data-after` (sélecteur de l'élément après lequel placer le bandeau), `data-src` (autre JSON), `data-lang`.

## Réglages du FTDX101MP

- Port **Enhanced COM Port** dans Chrome (le Standard sert au PTT).
- CAT RATE au choix (la page le trouve), CAT RTS sur ON et « Signal RTS : actif » dans Settings.
- Un port série = un seul programme : fermez WSJT-X / Swisslog s'ils utilisent ce port.

## Limites connues

- Swisslog : un navigateur ne peut pas écrire directement dans Swisslog. On passe par l'export ADIF de l'onglet Log.
- Les filtres Country / State filtrent l'affichage de la page, pas le cluster lui-même.
- Formats lus sur OP0P : sh/wcy, sh/ann, sh/users, dir, sh/wx. Le format exact de sh/wwv et des talk reçus n'a pas pu être vu ; s'ils ne s'affichent pas, envoyez-moi la ligne de la console.
