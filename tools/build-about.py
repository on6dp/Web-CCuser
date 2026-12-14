#!/usr/bin/env python3
"""Public presentation pages of CC User Web (EN, FR, NL, DE) and the sitemap.

    python3 tools/build-about.py

Writes site/about.html (English), site/about-fr|nl|de.html and site/sitemap.xml.
ccuser-update copies site/ into /var/www/ccuser/, so the pages are served at
https://cluster.op0p.be/ccuser/about.html … Run it again after each version change
(it reads version.json). No external resources (fonts, scripts, trackers).
"""
import datetime, html, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://cluster.op0p.be'
APP = SITE + '/ccuser/'
REPO = 'https://github.com/on6dp/Web-CCuser'
PATHS = {'en': '/ccuser/about.html', 'fr': '/ccuser/about-fr.html', 'nl': '/ccuser/about-nl.html', 'de': '/ccuser/about-de.html'}
LOCALE = {'en': 'en_GB', 'fr': 'fr_BE', 'nl': 'nl_BE', 'de': 'de_DE'}
IMG = {'dx': (1600, 900), 'bands': (1600, 900), 'country': (1600, 900), 'config': (1600, 900)}
RIGS = 'Yaesu FTDX101MP / D, FTDX10, FTX-1, FT-710, FT-991 / 991A, FT-891, FTDX5000, FTDX3000, Icom IC-7300, IC-7610, IC-705, IC-9700, IC-7100'
TABS = 'Settings, Country, State, Bands, Users, DX, WWV, Login, Ann, Wx, Mail, Talk, Alarms, Log, LogLink, Config'
LOGGERS = 'Swisslog, Log4OM, HRD, Logger32, DXLab, DX4WIN, N1MM+, GridTracker'

T = {}
T['en'] = dict(
    title='CC User Web — DX cluster client in your browser, with transceiver control',
    desc='Web version of the CC User DX cluster client (VE7CC): CC Cluster and DXSpider spots, filters, alarms, LoTW / eQSL marks; one click on a frequency tunes your Yaesu or Icom and fills Swisslog, Log4OM, HRD, N1MM+…',
    nav=['Features', 'TRX', 'Logging', 'FAQ'], open='Open CC User Web',
    eyebrow='DX cluster client for radio amateurs',
    h1='CC User in your web browser — and one click tunes your rig.',
    lead='CC User Web brings the CC User DX cluster client by VE7CC to a web page: all its tabs, filters and alarms, several cluster nodes at once. One click on a spot’s frequency puts your transceiver on that frequency and in the right mode, and can fill the QSO entry of your logging program.',
    cta=['Open CC User Web', 'View on GitHub'], facts='Version {v} · Chrome or Edge · user guide in EN, FR, NL, DE',
    cap_dx='The DX list: spotter, node, frequency, mode, DX, country, CQ / ITU zones, bearing and distance, with the band panel on the right.',
    s_feat=('All of CC User, in a web page', 'Nothing to install: open the page, enter your callsign and connect to your favourite DX cluster nodes.'),
    c_feat=[
        ('Tabs', 'Every CC User tab', TABS + ' — with the Configuration and Set menus.'),
        ('Nodes', 'Several nodes at once', 'CC Cluster and DXSpider nodes side by side, a primary node for commands, and the world list of DX clusters to add one in a click.'),
        ('DX list', 'Read it at a glance', 'CC User colours, sorting, per-column filters, bands and modes, bearing and distance, sunrise and sunset at the DX.'),
        ('Filters', 'Node filters', 'Country, State and Bands filters: Ask Cluster reads them, Tell Cluster sends them and checks that the node took them.'),
        ('Alarms', 'New ones first', 'Import your ADIF log: new country, new band, new mode in colour; watched callsigns and states; sound and notification.'),
        ('QSL', 'LoTW and eQSL', '+ LoTW, - eQSL, = both in front of the callsign; Reject All Except LoTW + eQSL.'),
    ],
    cap_bands='Bands tab: the node’s band / mode filter and the missed spots requested at connection.',
    cap_country='Country tab: the node’s prefix filters, continent by continent.',
    s_trx=('One click, and the rig is there', 'Web Serial in Chrome or Edge talks to your transceiver over its USB cable — no driver bridge, no extra program.'),
    c_trx=[
        ('Frequency and mode', 'The right mode', 'FT8 / FT4 / PSK → DATA-U, RTTY → RTTY-L, CW → CW, phone → LSB below 10 MHz, USB above; from the spot comment, otherwise the IARU Region 1 band plan.'),
        ('Rigs', 'Yaesu and Icom', RIGS + '.'),
        ('Two receivers', 'MAIN or SUB', 'Ctrl+click tunes the other receiver (SUB / VFO-B); right-click on the frequency lets you choose the mode yourself.'),
    ],
    s_log=('Straight into your logging program', 'The same click can fill the QSO entry of your logger with the callsign, frequency, mode and locator.'),
    c_log=[
        ('UDP WSJT-X', 'Swisslog, Log4OM, GridTracker', 'The spot leaves as a WSJT-X UDP message: these programs fill their QSO entry by themselves.'),
        ('Local DX cluster', 'HRD, Logger32, DXLab, DX4WIN, N1MM+', 'A local cluster on 127.0.0.1 port 7310 puts the spot at the top of their cluster window.'),
        ('CC User Web Link', 'A small helper on the PC', 'A Python program that runs in the background and starts with Windows; install and update in one click.'),
        ('ADIF', 'Log tab', 'A small logbook filled from the chosen spot and the rig, exported as ADIF.'),
    ],
    cap_config='Config tab: your details and the node connections, each with its own login and SSID.',
    s_how=('How it works', 'A browser cannot open a telnet session, so a small WebSocket relay on the web server does it: it only connects to DX cluster nodes, never to private addresses. Your settings, logbook and spots stay in your browser.'),
    how=[('DX cluster nodes', 'CC Cluster, DXSpider (telnet)'), ('Web server', 'cluster.op0p.be, WebSocket relay'), ('Your browser', 'Chrome or Edge'), ('Your shack', 'TRX over USB, logger over UDP')],
    links=['telnet', 'HTTPS', 'USB · UDP'],
    s_need=('What you need', ''),
    c_need=[
        ('Browser', 'Chrome or Edge', 'On Windows, macOS or Linux. Firefox and Safari show the spots but cannot control the TRX (no Web Serial).'),
        ('Transceiver', 'A USB cable', 'The rig’s USB port (Enhanced COM Port on Yaesu). Close any other program that uses the same port.'),
        ('Logging program', 'Optional', 'Python on the PC for CC User Web Link, if you want each click to reach your logger.'),
    ],
    s_host=('Run it on your own server', 'CC User Web is a single page plus a small relay in Python 3 (standard library only) behind nginx. New versions install from the page itself: Help > Update.'),
    docs='Documentation', doc_links=[('Source code and installation', REPO), ('CC User manual (ZL2iFB, PDF)', 'https://www.g4ifb.com/CC_User_Manual.pdf')],
    s_faq='Frequently asked questions',
    faq=[
        ('Do I need to install CC User?', 'No. CC User Web runs in Google Chrome or Microsoft Edge; you only enter your callsign and the nodes you want.'),
        ('Which DX clusters can I use?', 'CC Cluster nodes (with the CC11 format of CC User) and DXSpider nodes, several at the same time; the page offers the world list of DX clusters.'),
        ('Which transceivers can it tune?', RIGS + ', through Web Serial and the rig’s USB cable.'),
        ('Does it work in Firefox or Safari?', 'The spots and filters do, but not the transceiver control: Web Serial only exists in Chrome and Edge.'),
        ('Can it fill my logging program?', 'Yes, with CC User Web Link on the PC: ' + LOGGERS + ', or an ADIF export from the Log tab.'),
        ('Where are my settings kept?', 'In your browser. Updating the page does not touch your settings, logbook or kept spots.'),
    ],
    foot='CC User Web · by ON6DP · CC User and CC Cluster are programs by VE7CC', lang_label='Language',
)
T['fr'] = dict(
    title='CC User Web — client DX cluster dans le navigateur, avec pilotage du TRX',
    desc='Version web du client DX cluster CC User (VE7CC) : spots CC Cluster et DXSpider, filtres, alarmes, marques LoTW / eQSL ; un clic sur la fréquence règle votre Yaesu ou Icom et remplit Swisslog, Log4OM, HRD, N1MM+…',
    nav=['Fonctions', 'TRX', 'Logiciel de log', 'Questions'], open='Ouvrir CC User Web',
    eyebrow='Client DX cluster pour radioamateurs',
    h1='CC User dans votre navigateur — et un clic règle votre TRX.',
    lead='CC User Web reprend le client DX cluster CC User de VE7CC dans une page web : tous ses onglets, ses filtres et ses alarmes, plusieurs nœuds en même temps. Un clic sur la fréquence d’un spot met votre transceiver sur la fréquence et dans le bon mode, et peut remplir la saisie de QSO de votre logiciel de log.',
    cta=['Ouvrir CC User Web', 'Voir sur GitHub'], facts='Version {v} · Chrome ou Edge · guide en FR, EN, NL, DE',
    cap_dx='La liste DX : spotter, nœud, fréquence, mode, DX, pays, zones CQ / ITU, direction et distance, avec le panneau des bandes à droite.',
    s_feat=('Tout CC User, dans une page web', 'Rien à installer : ouvrez la page, entrez votre indicatif et connectez-vous à vos nœuds DX cluster préférés.'),
    c_feat=[
        ('Onglets', 'Tous les onglets de CC User', TABS + ' — avec les menus Configuration et Set.'),
        ('Nœuds', 'Plusieurs nœuds à la fois', 'Nœuds CC Cluster et DXSpider côte à côte, un nœud principal pour les commandes, et la liste mondiale des DX clusters pour en ajouter un d’un clic.'),
        ('Liste DX', 'Lisible d’un coup d’œil', 'Couleurs de CC User, tri, filtres par colonne, bandes et modes, direction et distance, lever et coucher du soleil chez le DX.'),
        ('Filtres', 'Filtres du nœud', 'Filtres Country, State et Bands : Ask Cluster les lit, Tell Cluster les envoie et vérifie que le nœud les a pris.'),
        ('Alarmes', 'Les nouveaux d’abord', 'Importez votre log ADIF : nouveau pays, nouvelle bande, nouveau mode en couleur ; indicatifs et états surveillés ; son et notification.'),
        ('QSL', 'LoTW et eQSL', '+ LoTW, - eQSL, = les deux devant l’indicatif ; Reject All Except LoTW + eQSL.'),
    ],
    cap_bands='Onglet Bands : le filtre bandes / modes du nœud et les spots manqués demandés à la connexion.',
    cap_country='Onglet Country : les filtres de préfixes du nœud, continent par continent.',
    s_trx=('Un clic, et le TRX y va', 'Le Web Serial de Chrome ou Edge parle à votre transceiver par son câble USB — sans programme intermédiaire.'),
    c_trx=[
        ('Fréquence et mode', 'Le bon mode', 'FT8 / FT4 / PSK → DATA-U, RTTY → RTTY-L, CW → CW, phonie → LSB sous 10 MHz, USB au-dessus ; d’après le commentaire du spot, sinon le plan de bande IARU Région 1.'),
        ('TRX', 'Yaesu et Icom', RIGS + '.'),
        ('Deux récepteurs', 'MAIN ou SUB', 'Ctrl+clic règle l’autre récepteur (SUB / VFO-B) ; clic droit sur la fréquence pour choisir le mode vous-même.'),
    ],
    s_log=('Directement dans votre logiciel de log', 'Le même clic peut remplir la saisie de QSO de votre logiciel avec l’indicatif, la fréquence, le mode et le locator.'),
    c_log=[
        ('UDP WSJT-X', 'Swisslog, Log4OM, GridTracker', 'Le spot part en message UDP WSJT-X : ces programmes remplissent seuls leur saisie de QSO.'),
        ('DX cluster local', 'HRD, Logger32, DXLab, DX4WIN, N1MM+', 'Un cluster local sur 127.0.0.1 port 7310 met le spot en tête de leur fenêtre cluster.'),
        ('CC User Web Link', 'Un petit programme sur le PC', 'Un programme Python qui tourne en arrière-plan et démarre avec Windows ; installation et mise à jour en un clic.'),
        ('ADIF', 'Onglet Log', 'Un petit carnet rempli depuis le spot choisi et le TRX, exporté en ADIF.'),
    ],
    cap_config='Onglet Config : vos informations et les connexions aux nœuds, chacune avec son indicatif et son SSID.',
    s_how=('Comment ça marche', 'Un navigateur ne peut pas ouvrir de session telnet : un petit relais WebSocket sur le serveur web s’en charge. Il ne se connecte qu’à des nœuds DX cluster, jamais à des adresses privées. Vos réglages, votre carnet et vos spots restent dans votre navigateur.'),
    how=[('Nœuds DX cluster', 'CC Cluster, DXSpider (telnet)'), ('Serveur web', 'cluster.op0p.be, relais WebSocket'), ('Votre navigateur', 'Chrome ou Edge'), ('Votre shack', 'TRX par USB, logiciel de log par UDP')],
    links=['telnet', 'HTTPS', 'USB · UDP'],
    s_need=('Ce qu’il vous faut', ''),
    c_need=[
        ('Navigateur', 'Chrome ou Edge', 'Sous Windows, macOS ou Linux. Firefox et Safari affichent les spots mais ne pilotent pas le TRX (pas de Web Serial).'),
        ('Transceiver', 'Un câble USB', 'Le port USB du TRX (Enhanced COM Port chez Yaesu). Fermez tout autre programme qui utilise le même port.'),
        ('Logiciel de log', 'En option', 'Python sur le PC pour CC User Web Link, si vous voulez que chaque clic arrive dans votre logiciel de log.'),
    ],
    s_host=('Sur votre propre serveur', 'CC User Web, c’est une page et un petit relais en Python 3 (bibliothèque standard seulement) derrière nginx. Les nouvelles versions s’installent depuis la page : Help > Update.'),
    docs='Documentation', doc_links=[('Code source et installation', REPO), ('Manuel de CC User (ZL2iFB, PDF)', 'https://www.g4ifb.com/CC_User_Manual.pdf')],
    s_faq='Questions fréquentes',
    faq=[
        ('Faut-il installer CC User ?', 'Non. CC User Web tourne dans Google Chrome ou Microsoft Edge ; il suffit d’entrer votre indicatif et les nœuds voulus.'),
        ('Quels DX clusters puis-je utiliser ?', 'Les nœuds CC Cluster (avec le format CC11 de CC User) et DXSpider, plusieurs à la fois ; la page propose la liste mondiale des DX clusters.'),
        ('Quels transceivers peut-il régler ?', RIGS + ', par Web Serial et le câble USB du TRX.'),
        ('Ça marche dans Firefox ou Safari ?', 'Les spots et les filtres oui, le pilotage du TRX non : le Web Serial n’existe que dans Chrome et Edge.'),
        ('Peut-il remplir mon logiciel de log ?', 'Oui, avec CC User Web Link sur le PC : ' + LOGGERS + ', ou un export ADIF depuis l’onglet Log.'),
        ('Où sont gardés mes réglages ?', 'Dans votre navigateur. Une mise à jour de la page ne touche ni vos réglages, ni votre carnet, ni les spots gardés.'),
    ],
    foot='CC User Web · par ON6DP · CC User et CC Cluster sont des programmes de VE7CC', lang_label='Langue',
)
T['nl'] = dict(
    title='CC User Web — DX-clusterclient in uw browser, met bediening van de transceiver',
    desc='Webversie van de DX-clusterclient CC User (VE7CC): spots van CC Cluster en DXSpider, filters, alarmen, LoTW / eQSL; één klik op een frequentie stemt uw Yaesu of Icom af en vult Swisslog, Log4OM, HRD, N1MM+…',
    nav=['Functies', 'TRX', 'Logprogramma', 'Vragen'], open='CC User Web openen',
    eyebrow='DX-clusterclient voor radioamateurs',
    h1='CC User in uw webbrowser — en één klik stemt uw transceiver af.',
    lead='CC User Web brengt de DX-clusterclient CC User van VE7CC naar een webpagina: alle tabbladen, filters en alarmen, meerdere nodes tegelijk. Eén klik op de frequentie van een spot zet uw transceiver op die frequentie en in de juiste mode, en kan de QSO-invoer van uw logprogramma invullen.',
    cta=['CC User Web openen', 'Bekijken op GitHub'], facts='Versie {v} · Chrome of Edge · handleiding in NL, EN, FR, DE',
    cap_dx='De DX-lijst: spotter, node, frequentie, mode, DX, land, CQ- / ITU-zones, richting en afstand, met het bandpaneel rechts.',
    s_feat=('Heel CC User, in een webpagina', 'Niets te installeren: open de pagina, vul uw roepnaam in en verbind met uw favoriete DX-clusternodes.'),
    c_feat=[
        ('Tabbladen', 'Alle tabbladen van CC User', TABS + ' — met de menu’s Configuration en Set.'),
        ('Nodes', 'Meerdere nodes tegelijk', 'CC Cluster- en DXSpider-nodes naast elkaar, een hoofdnode voor de commando’s, en de wereldlijst van DX-clusters om er met één klik een toe te voegen.'),
        ('DX-lijst', 'In één oogopslag', 'Kleuren van CC User, sorteren, filters per kolom, banden en modes, richting en afstand, zonsopgang en -ondergang bij de DX.'),
        ('Filters', 'Filters van de node', 'Filters Country, State en Bands: Ask Cluster leest ze, Tell Cluster stuurt ze en controleert of de node ze overnam.'),
        ('Alarmen', 'Eerst de nieuwe', 'Importeer uw ADIF-log: nieuw land, nieuwe band, nieuwe mode in kleur; bewaakte roepnamen en staten; geluid en melding.'),
        ('QSL', 'LoTW en eQSL', '+ LoTW, - eQSL, = beide voor de roepnaam; Reject All Except LoTW + eQSL.'),
    ],
    cap_bands='Tabblad Bands: het band- / modefilter van de node en de gemiste spots die bij de verbinding gevraagd worden.',
    cap_country='Tabblad Country: de prefixfilters van de node, continent per continent.',
    s_trx=('Eén klik, en de transceiver staat er', 'Web Serial in Chrome of Edge praat met uw transceiver via zijn USB-kabel — zonder tussenprogramma.'),
    c_trx=[
        ('Frequentie en mode', 'De juiste mode', 'FT8 / FT4 / PSK → DATA-U, RTTY → RTTY-L, CW → CW, telefonie → LSB onder 10 MHz, USB erboven; volgens het commentaar van de spot, anders het IARU-bandplan Regio 1.'),
        ('Transceivers', 'Yaesu en Icom', RIGS + '.'),
        ('Twee ontvangers', 'MAIN of SUB', 'Ctrl+klik stemt de andere ontvanger af (SUB / VFO-B); rechtsklik op de frequentie om zelf de mode te kiezen.'),
    ],
    s_log=('Rechtstreeks in uw logprogramma', 'Dezelfde klik kan de QSO-invoer van uw logprogramma invullen met roepnaam, frequentie, mode en locator.'),
    c_log=[
        ('UDP WSJT-X', 'Swisslog, Log4OM, GridTracker', 'De spot vertrekt als WSJT-X-UDP-bericht: deze programma’s vullen hun QSO-invoer vanzelf in.'),
        ('Lokale DX-cluster', 'HRD, Logger32, DXLab, DX4WIN, N1MM+', 'Een lokale cluster op 127.0.0.1 poort 7310 zet de spot bovenaan hun clustervenster.'),
        ('CC User Web Link', 'Een klein programma op de pc', 'Een Python-programma dat op de achtergrond draait en met Windows start; installeren en bijwerken met één klik.'),
        ('ADIF', 'Tabblad Log', 'Een klein logboek, ingevuld vanuit de gekozen spot en de transceiver, geëxporteerd in ADIF.'),
    ],
    cap_config='Tabblad Config: uw gegevens en de verbindingen met de nodes, elk met eigen roepnaam en SSID.',
    s_how=('Hoe het werkt', 'Een browser kan geen telnetsessie openen: een kleine WebSocket-relay op de webserver doet dat. Hij verbindt alleen met DX-clusternodes, nooit met privéadressen. Uw instellingen, logboek en spots blijven in uw browser.'),
    how=[('DX-clusternodes', 'CC Cluster, DXSpider (telnet)'), ('Webserver', 'cluster.op0p.be, WebSocket-relay'), ('Uw browser', 'Chrome of Edge'), ('Uw shack', 'transceiver via USB, logprogramma via UDP')],
    links=['telnet', 'HTTPS', 'USB · UDP'],
    s_need=('Wat u nodig hebt', ''),
    c_need=[
        ('Browser', 'Chrome of Edge', 'Onder Windows, macOS of Linux. Firefox en Safari tonen de spots, maar bedienen de transceiver niet (geen Web Serial).'),
        ('Transceiver', 'Een USB-kabel', 'De USB-poort van de transceiver (Enhanced COM Port bij Yaesu). Sluit elk ander programma dat dezelfde poort gebruikt.'),
        ('Logprogramma', 'Optioneel', 'Python op de pc voor CC User Web Link, als u wilt dat elke klik in uw logprogramma aankomt.'),
    ],
    s_host=('Op uw eigen server', 'CC User Web is één pagina en een kleine relay in Python 3 (alleen standaardbibliotheek) achter nginx. Nieuwe versies installeert u vanuit de pagina: Help > Update.'),
    docs='Documentatie', doc_links=[('Broncode en installatie', REPO), ('Handleiding van CC User (ZL2iFB, PDF)', 'https://www.g4ifb.com/CC_User_Manual.pdf')],
    s_faq='Veelgestelde vragen',
    faq=[
        ('Moet ik CC User installeren?', 'Nee. CC User Web draait in Google Chrome of Microsoft Edge; u vult alleen uw roepnaam en de gewenste nodes in.'),
        ('Welke DX-clusters kan ik gebruiken?', 'CC Cluster-nodes (met het CC11-formaat van CC User) en DXSpider-nodes, meerdere tegelijk; de pagina biedt de wereldlijst van DX-clusters aan.'),
        ('Welke transceivers kan hij afstemmen?', RIGS + ', via Web Serial en de USB-kabel van de transceiver.'),
        ('Werkt het in Firefox of Safari?', 'De spots en filters wel, de bediening van de transceiver niet: Web Serial bestaat alleen in Chrome en Edge.'),
        ('Kan het mijn logprogramma invullen?', 'Ja, met CC User Web Link op de pc: ' + LOGGERS + ', of een ADIF-export vanuit het tabblad Log.'),
        ('Waar worden mijn instellingen bewaard?', 'In uw browser. Een update van de pagina raakt uw instellingen, logboek en bewaarde spots niet aan.'),
    ],
    foot='CC User Web · door ON6DP · CC User en CC Cluster zijn programma’s van VE7CC', lang_label='Taal',
)
T['de'] = dict(
    title='CC User Web — DX-Cluster-Client im Browser, mit Transceiver-Steuerung',
    desc='Webversion des DX-Cluster-Clients CC User (VE7CC): Spots von CC Cluster und DXSpider, Filter, Alarme, LoTW / eQSL; ein Klick auf eine Frequenz stimmt Ihren Yaesu oder Icom ab und füllt Swisslog, Log4OM, HRD, N1MM+…',
    nav=['Funktionen', 'TRX', 'Logprogramm', 'Fragen'], open='CC User Web öffnen',
    eyebrow='DX-Cluster-Client für Funkamateure',
    h1='CC User in Ihrem Webbrowser — und ein Klick stimmt Ihr Gerät ab.',
    lead='CC User Web bringt den DX-Cluster-Client CC User von VE7CC in eine Webseite: alle Reiter, Filter und Alarme, mehrere Knoten gleichzeitig. Ein Klick auf die Frequenz eines Spots setzt Ihren Transceiver auf diese Frequenz und in die richtige Betriebsart und kann die QSO-Eingabe Ihres Logprogramms füllen.',
    cta=['CC User Web öffnen', 'Auf GitHub ansehen'], facts='Version {v} · Chrome oder Edge · Anleitung auf DE, EN, FR, NL',
    cap_dx='Die DX-Liste: Spotter, Knoten, Frequenz, Betriebsart, DX, Land, CQ- / ITU-Zonen, Richtung und Entfernung, mit dem Bandfeld rechts.',
    s_feat=('Das ganze CC User, in einer Webseite', 'Nichts zu installieren: Seite öffnen, Rufzeichen eingeben und mit Ihren bevorzugten DX-Cluster-Knoten verbinden.'),
    c_feat=[
        ('Reiter', 'Alle Reiter von CC User', TABS + ' — mit den Menüs Configuration und Set.'),
        ('Knoten', 'Mehrere Knoten gleichzeitig', 'CC-Cluster- und DXSpider-Knoten nebeneinander, ein Hauptknoten für die Befehle und die Weltliste der DX-Cluster, um einen mit einem Klick hinzuzufügen.'),
        ('DX-Liste', 'Auf einen Blick', 'Farben von CC User, Sortierung, Filter pro Spalte, Bänder und Betriebsarten, Richtung und Entfernung, Sonnenauf- und -untergang beim DX.'),
        ('Filter', 'Filter des Knotens', 'Filter Country, State und Bands: Ask Cluster liest sie, Tell Cluster sendet sie und prüft, ob der Knoten sie übernommen hat.'),
        ('Alarme', 'Neues zuerst', 'Importieren Sie Ihr ADIF-Log: neues Land, neues Band, neue Betriebsart farbig; beobachtete Rufzeichen und Staaten; Ton und Benachrichtigung.'),
        ('QSL', 'LoTW und eQSL', '+ LoTW, - eQSL, = beides vor dem Rufzeichen; Reject All Except LoTW + eQSL.'),
    ],
    cap_bands='Reiter Bands: der Band- / Betriebsartenfilter des Knotens und die beim Verbinden angeforderten verpassten Spots.',
    cap_country='Reiter Country: die Präfixfilter des Knotens, Kontinent für Kontinent.',
    s_trx=('Ein Klick, und das Gerät ist da', 'Web Serial in Chrome oder Edge spricht über das USB-Kabel mit Ihrem Transceiver — ohne Zwischenprogramm.'),
    c_trx=[
        ('Frequenz und Betriebsart', 'Die richtige Betriebsart', 'FT8 / FT4 / PSK → DATA-U, RTTY → RTTY-L, CW → CW, Telefonie → LSB unter 10 MHz, USB darüber; nach dem Kommentar des Spots, sonst nach dem IARU-Bandplan Region 1.'),
        ('Geräte', 'Yaesu und Icom', RIGS + '.'),
        ('Zwei Empfänger', 'MAIN oder SUB', 'Strg+Klick stimmt den anderen Empfänger ab (SUB / VFO-B); Rechtsklick auf die Frequenz, um die Betriebsart selbst zu wählen.'),
    ],
    s_log=('Direkt in Ihr Logprogramm', 'Derselbe Klick kann die QSO-Eingabe Ihres Logprogramms mit Rufzeichen, Frequenz, Betriebsart und Locator füllen.'),
    c_log=[
        ('UDP WSJT-X', 'Swisslog, Log4OM, GridTracker', 'Der Spot geht als WSJT-X-UDP-Nachricht hinaus: diese Programme füllen ihre QSO-Eingabe selbst.'),
        ('Lokaler DX-Cluster', 'HRD, Logger32, DXLab, DX4WIN, N1MM+', 'Ein lokaler Cluster auf 127.0.0.1 Port 7310 setzt den Spot oben in ihr Cluster-Fenster.'),
        ('CC User Web Link', 'Ein kleines Programm auf dem PC', 'Ein Python-Programm, das im Hintergrund läuft und mit Windows startet; Installation und Update mit einem Klick.'),
        ('ADIF', 'Reiter Log', 'Ein kleines Logbuch, aus dem gewählten Spot und dem Gerät gefüllt, als ADIF exportiert.'),
    ],
    cap_config='Reiter Config: Ihre Angaben und die Verbindungen zu den Knoten, jede mit eigenem Rufzeichen und SSID.',
    s_how=('So funktioniert es', 'Ein Browser kann keine Telnet-Sitzung öffnen: ein kleines WebSocket-Relais auf dem Webserver übernimmt das. Es verbindet nur mit DX-Cluster-Knoten, nie mit privaten Adressen. Ihre Einstellungen, Ihr Logbuch und Ihre Spots bleiben in Ihrem Browser.'),
    how=[('DX-Cluster-Knoten', 'CC Cluster, DXSpider (Telnet)'), ('Webserver', 'cluster.op0p.be, WebSocket-Relais'), ('Ihr Browser', 'Chrome oder Edge'), ('Ihr Shack', 'Transceiver per USB, Logprogramm per UDP')],
    links=['Telnet', 'HTTPS', 'USB · UDP'],
    s_need=('Was Sie brauchen', ''),
    c_need=[
        ('Browser', 'Chrome oder Edge', 'Unter Windows, macOS oder Linux. Firefox und Safari zeigen die Spots, steuern aber den Transceiver nicht (kein Web Serial).'),
        ('Transceiver', 'Ein USB-Kabel', 'Der USB-Anschluss des Geräts (Enhanced COM Port bei Yaesu). Schließen Sie jedes andere Programm, das denselben Port nutzt.'),
        ('Logprogramm', 'Optional', 'Python auf dem PC für CC User Web Link, wenn jeder Klick in Ihrem Logprogramm ankommen soll.'),
    ],
    s_host=('Auf Ihrem eigenen Server', 'CC User Web besteht aus einer Seite und einem kleinen Relais in Python 3 (nur Standardbibliothek) hinter nginx. Neue Versionen werden aus der Seite installiert: Help > Update.'),
    docs='Dokumentation', doc_links=[('Quellcode und Installation', REPO), ('Handbuch von CC User (ZL2iFB, PDF)', 'https://www.g4ifb.com/CC_User_Manual.pdf')],
    s_faq='Häufige Fragen',
    faq=[
        ('Muss ich CC User installieren?', 'Nein. CC User Web läuft in Google Chrome oder Microsoft Edge; Sie geben nur Ihr Rufzeichen und die gewünschten Knoten ein.'),
        ('Welche DX-Cluster kann ich nutzen?', 'CC-Cluster-Knoten (mit dem CC11-Format von CC User) und DXSpider-Knoten, mehrere gleichzeitig; die Seite bietet die Weltliste der DX-Cluster an.'),
        ('Welche Transceiver kann es abstimmen?', RIGS + ', über Web Serial und das USB-Kabel des Geräts.'),
        ('Funktioniert es in Firefox oder Safari?', 'Die Spots und Filter ja, die Steuerung des Transceivers nicht: Web Serial gibt es nur in Chrome und Edge.'),
        ('Kann es mein Logprogramm füllen?', 'Ja, mit CC User Web Link auf dem PC: ' + LOGGERS + ', oder per ADIF-Export aus dem Reiter Log.'),
        ('Wo werden meine Einstellungen gespeichert?', 'In Ihrem Browser. Ein Update der Seite berührt Ihre Einstellungen, Ihr Logbuch und die gespeicherten Spots nicht.'),
    ],
    foot='CC User Web · von ON6DP · CC User und CC Cluster sind Programme von VE7CC', lang_label='Sprache',
)

CSS = r"""
:root{--bg:#f4f6f9;--bg2:#e9eef5;--card:#fff;--line:#c9d3e0;--text:#10202f;--dim:#41546a;--acc:#0b6fbf;--hi:#e9f6ff;--r:14px}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.55 "Segoe UI",system-ui,-apple-system,Roboto,Arial,sans-serif;font-weight:600}
a{color:var(--acc)}
img{max-width:100%;height:auto;display:block}
.wrap{max-width:1180px;margin:0 auto;padding:0 16px}
header.top{position:sticky;top:0;z-index:5;background:rgba(255,255,255,.96);border-bottom:1px solid var(--line)}
header.top .wrap{display:flex;align-items:center;gap:14px;min-height:58px;flex-wrap:wrap;padding-top:6px;padding-bottom:6px}
.brand{font-weight:800;font-size:18px;color:var(--text);text-decoration:none}
.brand b{color:var(--acc)}
nav.menu{display:flex;gap:4px;flex-wrap:wrap;margin-left:auto}
nav.menu a{color:var(--dim);text-decoration:none;font-weight:700;font-size:14px;padding:6px 10px;border-radius:10px}
nav.menu a:hover{background:var(--bg2);color:var(--text)}
.langs{display:flex;gap:4px}
.langs a{font-weight:800;font-size:13px;color:var(--dim);text-decoration:none;border:1px solid var(--line);border-radius:10px;padding:4px 8px;background:#fff}
.langs a[aria-current]{color:#fff;background:var(--acc);border-color:var(--acc)}
.btn{display:inline-flex;align-items:center;gap:8px;font-weight:800;text-decoration:none;border-radius:12px;padding:11px 18px;border:2px solid var(--acc);color:#fff;background:var(--acc)}
.btn.ghost{background:#fff;color:var(--acc)}
.btn.small{padding:6px 12px;font-size:14px;border-radius:10px}
.hero{padding:40px 0 18px;background:linear-gradient(180deg,#dff1ff 0,var(--bg) 100%)}
.eyebrow{display:inline-block;font-weight:800;font-size:13px;letter-spacing:1.2px;text-transform:uppercase;color:var(--acc);border:1px solid #9cc8ea;border-radius:999px;padding:4px 12px;background:#fff}
h1{font-size:clamp(28px,4.4vw,46px);line-height:1.12;margin:14px 0 12px;font-weight:900}
h2{font-size:clamp(23px,3vw,32px);line-height:1.2;margin:0 0 10px;font-weight:900}
h3{font-size:18px;margin:2px 0 6px;font-weight:800}
.lead{font-size:clamp(16px,1.6vw,19px);color:var(--dim);max-width:880px}
.ctas{display:flex;gap:12px;flex-wrap:wrap;margin:20px 0 8px}
.facts{color:var(--dim);font-size:14px;font-weight:700}
figure{margin:22px 0 0}
figure img{border-radius:var(--r);border:1px solid var(--line);background:#fff}
figcaption{color:var(--dim);font-size:14px;margin-top:8px;font-weight:700}
section{padding:46px 0;border-top:1px solid var(--line)}
section.alt{background:var(--bg2)}
.intro{color:var(--dim);max-width:880px;margin:0 0 8px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px;margin-top:22px}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:16px 18px}
.card .tag{font-size:12px;letter-spacing:1px;text-transform:uppercase;color:var(--acc);font-weight:800}
.card p{margin:0;color:var(--dim);font-size:15px}
.figs{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.flow{display:flex;align-items:stretch;flex-wrap:wrap;margin-top:22px}
.flow .node{flex:1 1 180px;background:var(--card);border:2px solid var(--line);border-radius:var(--r);padding:14px;text-align:center}
.flow .node b{display:block;font-size:17px}
.flow .node span{color:var(--dim);font-size:14px}
.flow .node.srv{border-color:var(--acc);background:var(--hi)}
.flow .link{flex:0 0 auto;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:0 8px;color:var(--acc);font-weight:800;font-size:13px}
.flow .link i{font-style:normal;font-size:22px;line-height:1}
.docs{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
details{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:12px 16px;margin-top:10px}
summary{cursor:pointer;font-weight:800;font-size:17px}
details p{margin:8px 0 2px;color:var(--dim)}
footer{border-top:1px solid var(--line);padding:26px 0 40px;color:var(--dim);font-size:14px}
footer .wrap{display:flex;gap:16px;flex-wrap:wrap;align-items:center;justify-content:space-between}
@media (max-width:820px){.figs{grid-template-columns:1fr}nav.menu{display:none}.flow{flex-direction:column}.flow .link{padding:6px 0}.flow .link i{transform:rotate(90deg)}}
@media (max-width:480px){.btn{padding:10px 14px}}
"""

e = html.escape


def img(key, alt, lazy=True):
    w, h = IMG[key]
    return ('<img src="img/%s.jpg" srcset="img/%s-800.jpg 800w, img/%s.jpg %dw" sizes="(max-width: 1180px) 100vw, 1148px" width="%d" height="%d" alt="%s"%s>'
            % (key, key, key, w, w, h, e(alt), ' loading="lazy" decoding="async"' if lazy else ''))


def fig(key, cap, lazy=True):
    return '<figure>%s<figcaption>%s</figcaption></figure>' % (img(key, cap, lazy), e(cap))


def cards(items):
    return '<div class="grid">' + ''.join('<div class="card"><div class="tag">%s</div><h3>%s</h3><p>%s</p></div>' % (e(a), e(b), e(c)) for a, b, c in items) + '</div>'


def page(lang, ver):
    t = T[lang]
    url = SITE + PATHS[lang]
    alts = ''.join('<link rel="alternate" hreflang="%s" href="%s%s">' % (l, SITE, PATHS[l]) for l in PATHS)
    alts += '<link rel="alternate" hreflang="x-default" href="%s%s">' % (SITE, PATHS['en'])
    langs = ''.join('<a href="%s" hreflang="%s" lang="%s"%s>%s</a>' % (os.path.basename(PATHS[l]), l, l, ' aria-current="page"' if l == lang else '', l.upper()) for l in PATHS)
    ld = lambda o: '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    app = {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': 'CC User Web', 'applicationCategory': 'CommunicationApplication',
           'operatingSystem': 'Windows, macOS, Linux (Google Chrome, Microsoft Edge)', 'browserRequirements': 'Web Serial (Chrome or Edge) for transceiver control',
           'softwareVersion': ver, 'description': t['desc'], 'url': APP, 'inLanguage': lang, 'image': SITE + '/ccuser/img/og-%s.jpg' % lang,
           'screenshot': SITE + '/ccuser/img/dx.jpg', 'author': {'@type': 'Person', 'name': 'ON6DP'}, 'sameAs': [REPO]}
    faq = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in t['faq']]}
    flow = ''
    for i, (a, b) in enumerate(t['how']):
        if i:
            flow += '<div class="link" aria-hidden="true"><i>⇄</i>%s</div>' % e(t['links'][i - 1])
        flow += '<div class="node%s"><b>%s</b><span>%s</span></div>' % (' srv' if i == 1 else '', e(a), e(b))
    nav = t['nav']
    docs = ''.join('<a class="btn ghost small" href="%s" rel="noopener">%s</a>' % (h, e(n)) for n, h in t['doc_links'])
    faqh = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (e(q), e(a)) for q, a in t['faq'])
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t['title'])}</title>
<meta name="description" content="{e(t['desc'])}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
{alts}
<meta property="og:type" content="website">
<meta property="og:site_name" content="CC User Web">
<meta property="og:title" content="{e(t['title'])}">
<meta property="og:description" content="{e(t['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/ccuser/img/og-{lang}.jpg">
<meta property="og:image:alt" content="{e(t['title'])}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{LOCALE[lang]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE}/ccuser/img/og-{lang}.jpg">
<link rel="preload" as="image" href="img/dx.jpg" imagesrcset="img/dx-800.jpg 800w, img/dx.jpg 1600w" imagesizes="(max-width: 1180px) 100vw, 1148px">
<style>{CSS.strip()}</style>
{ld(app)}
{ld(faq)}
</head>
<body>
<header class="top"><div class="wrap">
<a class="brand" href="{os.path.basename(PATHS[lang])}"><b>CC User</b> Web</a>
<nav class="menu" aria-label="Menu"><a href="#features">{e(nav[0])}</a><a href="#trx">{e(nav[1])}</a><a href="#logging">{e(nav[2])}</a><a href="#faq">{e(nav[3])}</a></nav>
<div class="langs" role="navigation" aria-label="{e(t['lang_label'])}">{langs}</div>
<a class="btn small" href="./">{e(t['open'])}</a>
</div></header>
<main>
<div class="hero"><div class="wrap">
<span class="eyebrow">{e(t['eyebrow'])}</span>
<h1>{e(t['h1'])}</h1>
<p class="lead">{e(t['lead'])}</p>
<div class="ctas"><a class="btn" href="./">▶ {e(t['cta'][0])}</a><a class="btn ghost" href="{REPO}" rel="noopener">{e(t['cta'][1])}</a></div>
<p class="facts">{e(t['facts'].format(v=ver))}</p>
{fig('dx', t['cap_dx'], lazy=False)}
</div></div>

<section id="features"><div class="wrap">
<h2>{e(t['s_feat'][0])}</h2><p class="intro">{e(t['s_feat'][1])}</p>
{cards(t['c_feat'])}
<div class="figs">{fig('bands', t['cap_bands'])}{fig('country', t['cap_country'])}</div>
</div></section>

<section id="trx" class="alt"><div class="wrap">
<h2>{e(t['s_trx'][0])}</h2><p class="intro">{e(t['s_trx'][1])}</p>
{cards(t['c_trx'])}
</div></section>

<section id="logging"><div class="wrap">
<h2>{e(t['s_log'][0])}</h2><p class="intro">{e(t['s_log'][1])}</p>
{cards(t['c_log'])}
{fig('config', t['cap_config'])}
</div></section>

<section id="how" class="alt"><div class="wrap">
<h2>{e(t['s_how'][0])}</h2><p class="intro">{e(t['s_how'][1])}</p>
<div class="flow">{flow}</div>
</div></section>

<section id="need"><div class="wrap">
<h2>{e(t['s_need'][0])}</h2>
{cards(t['c_need'])}
<div class="ctas"><a class="btn" href="./">▶ {e(t['cta'][0])}</a></div>
</div></section>

<section id="host" class="alt"><div class="wrap">
<h2>{e(t['s_host'][0])}</h2><p class="intro">{e(t['s_host'][1])}</p>
<h3>{e(t['docs'])}</h3>
<div class="docs">{docs}</div>
</div></section>

<section id="faq"><div class="wrap">
<h2>{e(t['s_faq'])}</h2>
{faqh}
</div></section>
</main>
<footer><div class="wrap">
<span><b>{e(t['foot'])}</b> · <a href="{REPO}" rel="noopener">github.com/on6dp/Web-CCuser</a></span>
<span class="langs">{langs}</span>
</div></footer>
</body>
</html>
"""


def sitemap():
    day = datetime.date.today().isoformat()
    alts = ''.join('<xhtml:link rel="alternate" hreflang="%s" href="%s%s"/>' % (l, SITE, PATHS[l]) for l in PATHS)
    alts += '<xhtml:link rel="alternate" hreflang="x-default" href="%s%s"/>' % (SITE, PATHS['en'])
    urls = ['<url><loc>%s%s</loc><lastmod>%s</lastmod>%s</url>' % (SITE, PATHS[l], day, alts) for l in PATHS]
    urls.append('<url><loc>%s</loc><lastmod>%s</lastmod></url>' % (APP, day))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + '\n'.join(urls) + '\n</urlset>\n')


if __name__ == '__main__':
    ver = json.load(open(os.path.join(ROOT, 'version.json'), encoding='utf-8'))['version']
    out = os.path.join(ROOT, 'site')
    os.makedirs(out, exist_ok=True)
    for lang in PATHS:
        p = os.path.join(out, os.path.basename(PATHS[lang]))
        open(p, 'w', encoding='utf-8').write(page(lang, ver))
        print(p)
    open(os.path.join(out, 'sitemap.xml'), 'w', encoding='utf-8').write(sitemap())
    print(os.path.join(out, 'sitemap.xml'))
