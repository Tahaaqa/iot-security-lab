from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.text.paragraph import Paragraph
from docx.oxml import OxmlElement
from pathlib import Path

DOCX = Path(r"C:\Users\benzo\Documents\iot-security-lab\Etape_3_Guide_detaille_Documentation_technique.docx")
IMG = Path(r"C:\Users\benzo\Documents\iot-security-lab\presentation\qa\arch_diagram.png")
TABLE_SIZE = Pt(8.5)
BODY_SIZE = Pt(9.5)


def write_run(run, text):
    lines = text.split("\n")
    run.text = lines[0]
    for line in lines[1:]:
        run.add_break()
        run.add_text(line)


def set_para(p, text):
    if p.runs:
        first = p.runs[0]
        write_run(first, text)
        for r in p.runs[1:]:
            r._element.getparent().remove(r._element)
    else:
        r = p.add_run(text)
        r.font.name = "Arial"
        r.font.size = BODY_SIZE
    return p


def set_cell(cell, text, bold=None):
    p = cell.paragraphs[0]
    for extra in cell.paragraphs[1:]:
        extra._element.getparent().remove(extra._element)
    if p.runs:
        first = p.runs[0]
        write_run(first, text)
        for r in p.runs[1:]:
            r._element.getparent().remove(r._element)
    else:
        first = p.add_run(text)
        first.font.name = "Arial"
        first.font.size = TABLE_SIZE
    if bold is not None:
        first.font.bold = bold
    return cell


def insert_para_after(p, text, style=None):
    new_p = OxmlElement("w:p")
    p._element.addnext(new_p)
    para = Paragraph(new_p, p._parent)
    if style:
        para.style = style
    r = para.add_run(text)
    r.font.name = "Arial"
    r.font.size = BODY_SIZE if style is None else None
    return para


def add_table_after(anchor_para, headers, rows, widths=None):
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.style = doc.styles["Table Grid"]
    tbl.autofit = True
    hdr = tbl.rows[0].cells
    for i, h in enumerate(headers):
        set_cell(hdr[i], h, bold=True)
    for row in rows:
        cells = tbl.add_row().cells
        for i, value in enumerate(row):
            set_cell(cells[i], value)
    anchor_para._element.addnext(tbl._element)
    if widths:
        for row in tbl.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    return tbl


doc = Document(str(DOCX))
paras = doc.paragraphs
tables = doc.tables

# Cover
set_cell(tables[0].rows[1].cells[1], "IoT Security Lab — sécurisation d’un broker MQTT pour objets connectés")
set_cell(tables[0].rows[2].cells[1], "Taha Yassine Ben Zouari")
set_cell(tables[0].rows[3].cells[1], "9 novembre 2026")

# 1.1 Problem and objectives
set_cell(tables[1].rows[1].cells[1],
         "Un broker MQTT accessible en clair expose la télémétrie et les identifiants. L’anonymat et une ACL trop large permettent la lecture, l’écriture et la falsification des messages.")
set_cell(tables[1].rows[2].cells[1],
         "Construire un laboratoire reproductible, valider le fonctionnement, auditer une variante vulnérable, puis déployer et vérifier une variante sécurisée (TLS mutuel, ACL, segmentation, durcissement).")
set_cell(tables[1].rows[3].cells[1],
         "1. Publication de température et d’humidité par un ESP32 simulé.\n"
         "2. Abonnement du dashboard à la télémétrie.\n"
         "3. Commande d’un actionneur via un topic dédié.\n"
         "4. Journalisation et preuves versionnées.")
set_cell(tables[1].rows[4].cells[1],
         "Confidentialité : TLS 1.3 sur 8883.  Intégrité : TLS mutuel + ACL par identité.  Disponibilité : segmentation, limites de ressources et redémarrage contrôlé.")
set_cell(tables[1].rows[5].cells[1],
         "PC Windows 11, Docker Desktop/WSL2, broker Mosquitto 2.0.22, VM Kali 192.168.56.101, réseau host-only 192.168.56.0/24. Aucun système tiers.")

set_para(paras[13],
         "Le projet traite la sécurisation d’un broker MQTT utilisé pour la télémétrie d’objets connectés. "
         "La variante vulnérable expose les topics en clair et accepte des accès non authentifiés ; la variante sécurisée doit garantir confidentialité, intégrité et disponibilité tout en restant reproductible. "
         "Les utilisateurs concernés sont l’ESP32 simulé (publication), le dashboard (supervision) et l’administrateur (commandes) ; le poste Kali sert uniquement à l’audit autorisé.")

# 1.2 Architecture checkboxes and figure
for i in range(16, 22):
    set_para(paras[i], paras[i].text.replace("☐", "☒"))
for r in list(paras[23].runs):
    r._element.getparent().remove(r._element)
paras[23].alignment = WD_ALIGN_PARAGRAPH.CENTER
run = paras[23].add_run()
run.add_picture(str(IMG), width=Inches(6.6))

# 1.3 Inventory
set_para(paras[25],
         "L’inventaire ci-dessous correspond à la solution réellement déployée. Les composants C1 à C3 sont des conteneurs Docker sur le poste Windows ; C4 est la PKI locale ; C5 est la VM Kali d’audit. "
         "Les adresses 127.0.0.1 et 192.168.56.1 désignent les deux interfaces de publication du broker ; les réseaux Docker lab-devices et lab-apps sont internes.")

inv = [
    ("Broker Mosquitto", "Broker MQTT sécurisé : reçoit, authentifie et redistribue", "eclipse-mosquitto:2.0.22 (Debian, conteneur)", "mosquitto-secure ; 127.0.0.1:8883 et 192.168.56.1:8883 ; lab-devices + lab-apps + lab-edge", "☒ OK ☐ À corriger"),
    ("ESP32-01 simulé", "Publie température/humidité, lit les commandes", "Python 3.12.4 + paho-mqtt 2.2.0", "Conteneur/client sur lab-devices ; identité certificat esp32-01", "☒ OK ☐ À corriger"),
    ("Dashboard", "Abonné de supervision, lecture seule", "Python 3.12.4 + paho-mqtt 2.2.0", "Conteneur/client sur lab-apps ; identité certificat dashboard", "☒ OK ☐ À corriger"),
    ("PKI / CA locale", "Émet et signe les certificats serveur et clients", "OpenSSL 3.5.9, EC P-256", "secure/pki ; CA racine IoT Lab ; validité 1 an", "☒ OK ☐ À corriger"),
    ("Poste d’audit Kali", "Tests de scan, capture, accès et certificats", "Kali Linux, Nmap 7.991, Wireshark 4.6.9, OpenSSL 3.6.5, mosquitto clients 2.1.2", "VM VirtualBox 192.168.56.101 ; réseau host-only", "☒ OK ☐ À corriger"),
]
for i, row in enumerate(inv, start=1):
    for j, value in enumerate(row, start=1):
        set_cell(tables[2].rows[i].cells[j], value)

# 2.1 Operations
set_para(paras[29],
         "Le déploiement final a été stabilisé par le démarrage du conteneur mosquitto-secure avec l’image épinglée 2.0.22, l’application du TLS mutuel et de l’ACL, puis la correction du certificat serveur (SAN et serverAuth). "
         "Les tests fonctionnels ont été rejoués deux fois : 30/30 cycles par métrique, 100 % de réception, 0 valeur invalide. Les ports 1883 et 9001 ne sont plus exposés ; seul 8883 reste accessible.")
ops = [
    ("Broker Mosquitto", "docker compose -f secure/docker-compose.yml up -d ; image épinglée 2.0.22", "Conteneur mosquitto-secure démarré, listener 8883"),
    ("Réseaux Docker", "lab-devices/lab-apps internal ; lab-edge ; publication 127.0.0.1:8883 et 192.168.56.1:8883", "Isolation I1-I6 conforme ; 1883/9001 injoignables"),
    ("Broker + clients", "TLS mutuel, require_certificate true, ACL, clients esp32-01/dashboard/admin", "Connexions légitimes acceptées ; CN = identité"),
    ("Conteneur et ACL", "read_only, cap_drop ALL, no-new-privileges, pids 100, mem 128m, ACL par identité", "4 publications interdites refusées ; 0 message $SYS livré"),
    ("PKI / certificats", "Correction du SAN et de l’usage serverAuth du certificat serveur (commit d05c35f)", "Vérification chaîne/nom OK ; N6/N7 refusés"),
]
for i, row in enumerate(ops, start=1):
    for j, value in enumerate(row, start=1):
        set_cell(tables[3].rows[i].cells[j], value)

# 2.2 Controls
set_para(paras[32],
         "Les contrôles ont été exécutés depuis Windows et depuis Kali. Les commandes et résultats détaillés figurent dans le tableau 4 ; les preuves sont dans evidence/phase5-validation-secure/. "
         "Les tests négatifs N1 à N8 et les tests d’isolation I1 à I6 confirment le refus des accès non autorisés.")
controls = [
    ("docker compose ps ; docker logs mosquitto-secure", "mosquitto-secure Up ; log « mosquitto version 2.0.22 running » (broker-secure.log)"),
    ("Test TCP/8883 depuis Windows et Kali ; test 1883/9001", "8883 OK ; 1883 et 9001 timeout depuis Kali (phase 5)"),
    ("Non utilisée — adressage IP et alias Docker mosquitto-lab", "Alias mosquitto-lab résolu dans les réseaux Docker ; localhost/127.0.0.1 pour les clients locaux"),
    ("mosquitto_sub/pub avec certificats valides", "esp32-01 et dashboard connectés ; 60 OK / 0 non confirmé par run"),
    ("Nmap -p- depuis Kali ; tests d’isolation I1-I6", "8883 ouvert ; 1883/9001 filtrés ; Internet et lab-apps non joignables depuis lab-devices"),
    ("Connexion sans certificat, auto-signé, CA pirate, expiré, mauvais usage", "N1, N3, N4, N6, N7 refusés ; C1 accepté ; N8 publish admin refusé"),
    ("docker logs ; broker-secure.log", "Connexions avec CN, refus ACL, erreurs TLS horodatés"),
    ("2 runs x 30 cycles x 2 topics ; subscriber", "30/30 par métrique, 100 %, 0 invalide ; séries identiques à la référence"),
]
for i, row in enumerate(controls, start=1):
    for j, value in enumerate(row, start=1):
        set_cell(tables[4].rows[i].cells[j], value)

# 2.3 Anomalies
set_para(paras[34],
         "Le tableau 5 recense les anomalies rencontrées et leur état. Les scans interrompus et le décalage d’horloge de Kali sont documentés comme incidents de mesure ; "
         "les permissions de fichiers et le certificat serveur ont été corrigés avant la validation finale.")
anoms = [
    ("Scans Nmap interrompus (scan -sV -sC sur 3 ports, top 1000)", "Scans trop longs / timeouts", "Scans étagés, --max-retries 1, --min-rate borné ; fichiers INTERRUPTED conservés", "☒ Corrigée ☐ Ouverte"),
    ("Horloge Kali décalée jusqu’à ~1 h avant NTP", "Synchronisation NTP absente", "Synchronisation NTP ; horodatages antérieurs signalés comme non fiables", "☒ Corrigée ☐ Ouverte"),
    ("Certificat serveur sans SAN / usage serverAuth correct", "Contrainte de nom et d’usage non satisfaite", "Regénération avec SAN et serverAuth (commit d05c35f) ; vérification OpenSSL OK", "☒ Corrigée ☐ Ouverte"),
    ("Fichiers de configuration world-readable", "Permissions 0644", "Mode 0600, uid/gid 1883, volume read-only", "☒ Corrigée ☐ Ouverte"),
]
for i, row in enumerate(anoms, start=1):
    if i >= len(tables[5].rows):
        tables[5].add_row()
    for j, value in enumerate(row, start=1):
        set_cell(tables[5].rows[i].cells[j], value)

# 2.4 checkboxes
for i in range(36, 44):
    set_para(paras[i], paras[i].text.replace("☐", "☒"))

# 3.1 Backup method
set_para(paras[46],
         "Méthode retenue : export de configuration versionné dans Git (commit 26ebdcf) complété par les empreintes SHA-256 des fichiers critiques. "
         "Aucun snapshot de VM n’a été créé : le laboratoire est reconstructible par docker compose, et les données de test ne contiennent pas d’état métier à préserver. "
         "Cette méthode ne remplace pas une sauvegarde indépendante ; elle constitue une référence d’intégrité et de reproductibilité.")
set_para(paras[47],
         "Méthode retenue : export de configuration + dépôt Git ; pas de snapshot VM. Les secrets et clés privées ne sont pas copiés dans la sauvegarde documentaire.")

# 3.2 Procedure
set_para(paras[49], "Procédure effectuée, dans l’ordre :")
steps = [
    "1. Identifier : secure/docker-compose.yml, secure/mosquitto/config/mosquitto.conf, secure/mosquitto/config/acl.conf, secure/provision.ps1 et les certificats publics.",
    "2. Vérifier l’état stable : conteneur mosquitto-secure Up, 60 OK / 0 non confirmé, aucun trafic légitime en cours.",
    "3. Choisir : export de configuration versionné (Git) + empreintes SHA-256 ; pas de snapshot VM (laboratoire Docker reconstructible).",
    "4. Effectuer : commit 26ebdcf ; référence « iot-security-lab-secure-26ebdcf ».",
    "5. Vérifier : présence des fichiers et des empreintes SHA-256 ci-dessous.",
    "6. Intégrité : comparaison SHA-256 ; test de restauration non réalisé (reconstruction par docker compose non rejouée après l’export).",
    "7. Protéger : dépôt Git local, aucun secret dans le document ; clés privées non copiées.",
]
for idx, text in zip(range(50, 57), steps):
    set_para(paras[idx], text)
set_para(paras[57],
         "Résultat : commit 26ebdcf créé le 2026-11-08 à 21:22:58 +0100 ; les quatre fichiers de configuration totalisent 2 644 octets ; les empreintes SHA-256 sont conformes. "
         "Le test de restauration n’a pas été exécuté ; la reconstruction par docker compose reste la procédure de retour arrière documentée.")

# 3.3 Evidence checkboxes and figures
for i in range(59, 64):
    set_para(paras[i], paras[i].text.replace("☐", "☒"))
set_para(paras[59],
         "☒ Preuve d’export de configuration : commit 26ebdcf et empreintes SHA-256 (pas de capture de snapshot VM).")
set_para(paras[64],
         "Preuves disponibles : empreintes SHA-256 et référence du commit Git. Les figures 2 et 3 sont remplacées par ces preuves textuelles, car aucun snapshot de VM n’a été réalisé.")
set_para(paras[65],
         "Figure 2 — Export de configuration versionné : commit 26ebdcf (2026-11-08 21:22:58 +0100), fichiers secure/docker-compose.yml, mosquitto.conf, acl.conf et provision.ps1.")
set_para(paras[66],
         "Figure 3 — Vérification d’intégrité : comparaison des empreintes SHA-256 (tableau 7) ; résultat conforme. Restauration non réalisée : justification en section 3.2.")

# Table 7 backup evidence
t7 = tables[7]
set_cell(t7.rows[1].cells[1], "☐ Snapshot VM  ☐ Sauvegarde complète  ☒ Export de configuration  ☐ Autre : sans objet")
set_cell(t7.rows[2].cells[1], "secure/docker-compose.yml, secure/mosquitto/config/mosquitto.conf, secure/mosquitto/config/acl.conf, secure/provision.ps1 ; certificats publics (sans clés privées)")
set_cell(t7.rows[3].cells[1], "Git (dépôt local) + PowerShell Get-FileHash")
set_cell(t7.rows[4].cells[1], "iot-security-lab-secure-26ebdcf")
set_cell(t7.rows[5].cells[1], "2026-11-08 21:22:58 +0100 (commit 26ebdcf)")
set_cell(t7.rows[6].cells[1], "Dépôt local C:\\Users\\benzo\\Documents\\iot-security-lab ; commit Git 26ebdcf")
set_cell(t7.rows[7].cells[1], "2 644 octets (4 fichiers de configuration) ; certificats publics non comptés")
set_cell(t7.rows[8].cells[1], "Taha Yassine Ben Zouari")
set_cell(t7.rows[9].cells[1],
         "Méthode : SHA-256 (Get-FileHash). Résultat conforme : docker-compose.yml 364131BAE0E2E44E7C2D5705579C6188CB7B3192031F6C2735472CE269D660C7 ; mosquitto.conf 0607163467A6240EA04BCBA5AE8BD1EFE5660BD58BEA24012AECBD8EA7C74A04 ; acl.conf 4CCD3FA3BD7E143C4E75EBAA97202EE5A68DE437A2FD6F261D55C620D2D96C1B ; provision.ps1 6103DF1199EFD75923E0D943AC4F185989ECA3F726824C96F005026DBB4ED605.")
set_cell(t7.rows[10].cells[1],
         "☐ Réussi  ☐ Échoué  ☒ Non réalisé — justification : reconstruction par docker compose non rejouée après l’export ; procédure documentée.")

# 4.1 mapping after tree
set_para(paras[72],
         "Emplacements réels : schéma → figure 1 ; inventaire → tableau 2 ; plan d’adressage → section 1.3 et secure/docker-compose.yml ; configurations → secure/ ; "
         "procédures → README.md et docs/ ; journalisation → evidence/ ; sauvegarde → tableau 7 et commit 26ebdcf ; validation → docs/phase5-validation.md.")
insert_para_after(
    paras[70],
    "Correspondance réelle : 01_Architecture → docs/phase4-network-isolation.md ; 02_Inventaire_et_Adressage → ce document ; 03_Configurations → secure/ ; "
    "04_Procedures_Installation → README.md et scripts ; 05_Exploitation_et_Maintenance → docs/phase5-validation.md ; 06_Logs_et_Preuve_Validation → evidence/ ; "
    "07_Sauvegarde_Snapshot → commit 26ebdcf ; 08_Preparation_Etape4_Attaques → section 5.",
)

# 4.3 component sheet
set_para(paras[74],
         "La fiche ci-dessous décrit le composant principal, le broker Mosquitto sécurisé. Les mêmes rubriques peuvent être reprises pour les clients ESP32-01 et dashboard, dont les identités et droits sont définis dans acl.conf.")
t9 = tables[9]
t9_values = [
    "mosquitto-secure (broker MQTT)",
    "Broker publish/subscribe, terminaison TLS, authentification mTLS, application ACL",
    "eclipse-mosquitto:2.0.22 (image épinglée) sur Docker Desktop/WSL2",
    "Conteneur mosquitto-secure ; 127.0.0.1:8883 et 192.168.56.1:8883 ; réseaux lab-devices, lab-apps, lab-edge",
    "Listener MQTT TLS 8883 uniquement ; pas de 1883 ni 9001",
    "secure/mosquitto/config/mosquitto.conf (v1) ; secure/mosquitto/config/acl.conf (v1) ; secure/docker-compose.yml (v1)",
    "listener 8883 ; require_certificate true ; use_identity_as_username true ; allow_anonymous false ; max_packet_size 4096 ; sys_interval 0 ; ACL par identité",
    "TCP/8883 (MQTT over TLS 1.3) ; aucun port 1883/9001",
    "TLS mutuel ; ACL esp32-01/dashboard/admin ; conteneur non-root 1883 ; read_only ; cap_drop ALL ; no-new-privileges ; pids 100 ; mem 128m",
    "docker compose -f secure/docker-compose.yml up -d / down",
    "docker compose ps ; docker logs mosquitto-secure ; openssl s_client -connect 192.168.56.1:8883 ; mosquitto_sub/pub avec certificats",
    "Connexions légitimes acceptées, CN = identité, publications/lectures conformes ACL, refus des certificats invalides",
    "Dépend du volume mosq-secure-files (CA, certificats, clés) et de la PKI ; clés privées non documentées ; limites : pas de révocation CRL/OCSP.",
]
for i, value in enumerate(t9_values, start=1):
    set_cell(t9.rows[i].cells[1], value)

# 4.4 example config
set_para(paras[77],
         "L’exemple ci-dessous présente le fichier ACL réellement utilisé. Il illustre la correspondance entre l’identité du certificat (CN) et les droits MQTT.")
t10_values = [
    "secure/mosquitto/config/acl.conf",
    "Définir les droits de lecture/écriture par identité (CN du certificat).",
    "esp32-01 écrit ses topics temperature/humidity et lit command ; dashboard lit iot/+/temperature et humidity ; admin écrit iot/+/command ; tout le reste est refusé.",
    "acl_tests.py et acl_read_tests.py ; 4 publications interdites refusées ; R1-R7 conformes.",
    "evidence/phase4-secure-build/acl-hardened.txt et acl-read-hardened.txt",
]
for i, value in enumerate(t10_values, start=1):
    set_cell(tables[10].rows[i].cells[1], value)

# 4.5 checkboxes
for i in range(79, 87):
    set_para(paras[i], paras[i].text.replace("☐", "☒"))

# 5.2 catalog note
set_para(paras[97],
         "Le catalogue du tableau 11 est générique. Les scénarios retenus pour ce projet sont précisés dans la matrice du tableau 12 ; les scénarios non applicables (injection SQL, déni de service contrôlé) ne sont pas retenus.")

# 5.3 selection matrix
set_para(paras[99],
         "La matrice ci-dessous retient cinq attaques adaptées au broker MQTT. Toutes sont applicables au laboratoire et préparées à partir des preuves des phases 3 et 5.")
sel = [
    ("AT-01 — Reconnaissance et scan de ports", "☒ Oui ☐ Non", "Broker MQTT, ports 1883/8883/9001", "Réduction de surface, seul 8883, segmentation, filtrage", "☒ Haute ☐ Moyenne ☐ Faible"),
    ("AT-02 — Écoute passive et capture d’identifiants", "☒ Oui ☐ Non", "Trafic MQTT, identifiants, télémétrie", "TLS 1.3, pas de mot de passe en clair", "☒ Haute ☐ Moyenne ☐ Faible"),
    ("AT-03 — Accès anonyme / publication non autorisée", "☒ Oui ☐ Non", "Topics, télémétrie, commandes", "mTLS, ACL par identité, allow_anonymous false", "☒ Haute ☐ Moyenne ☐ Faible"),
    ("AT-04 — Usurpation d’identité par certificat", "☒ Oui ☐ Non", "Identité esp32-01/dashboard/admin", "PKI, vérification chaîne/nom/usage, mTLS", "☒ Haute ☐ Moyenne ☐ Faible"),
    ("AT-05 — Injection de télémétrie forgée", "☒ Oui ☐ Non", "Intégrité des mesures", "mTLS + ACL d’écriture par device ; limite : pas de signature applicative", "☐ Haute ☒ Moyenne ☐ Faible"),
]
for i, row in enumerate(sel, start=1):
    for j, value in enumerate(row, start=0):
        set_cell(tables[12].rows[i].cells[j], value)

# 5.4 detailed sheet AT-01
set_para(paras[101],
         "La fiche ci-dessous détaille AT-01. Les fiches synthétiques AT-02 à AT-05 sont regroupées dans le tableau 13b.")
t13 = tables[13]
t13_values = [
    "AT-01 — Reconnaissance et scan de ports",
    "Vérifier que la surface d’attaque est réduite au seul port 8883 et qu’aucun service inutile n’est exposé.",
    "Broker Mosquitto sécurisé et hôte 192.168.56.1",
    "Depuis Kali 192.168.56.101 vers 192.168.56.1 ; réseau host-only 192.168.56.0/24",
    "Kali prêt, broker démarré, autorisation de test, fenêtre planifiée, export de configuration disponible.",
    "Nmap 7.991 : -sn, -p-, -sV, scripts mqtt ; comparaison avec l’état vulnérable.",
    "Scan de découverte, scan complet TCP, identification des services et test des ports 1883/8883/9001 ; aucun trafic hors laboratoire.",
    "Seul TCP/8883 accessible ; 1883 et 9001 filtrés ; pas de version divulguée.",
    "Nmap ne voit que 8883 ouvert ; 1883/9001 en timeout/filtered.",
    "Logs broker et pare-feu/hôte ; pas d’IDS dédié ; détection = absence de connexion acceptée + traces de refus.",
    "kali/02-tls-params.nmap, broker-secure.log, phase3 06-all-ports.nmap pour la comparaison.",
    "Scan limité à 192.168.56.1 ; débit borné ; arrêt si impact ; autorisation de l’encadrant.",
    "Un seul port ouvert (8883) et aucun service 1883/9001 accessible.",
]
for i, value in enumerate(t13_values, start=1):
    set_cell(t13.rows[i].cells[1], value)

# Table 13b after P101
heading = insert_para_after(paras[101], "5.4.1. Synthèse des fiches AT-02 à AT-05", style="Heading 2")
add_table_after(
    heading,
    ["ID / attaque", "Actif ciblé", "Protection attendue", "Blocage attendu", "Détection attendue", "Preuves"],
    [
        ["AT-02 — Écoute passive", "Trafic MQTT, identifiants, télémétrie", "TLS 1.3", "Aucun mot de passe ni télémétrie en clair dans la capture", "Handshake TLS visible ; pas d’IDS dédié", "vulnerable-mqtt-clear.pcapng ; wireshark-connect-credentials-clear.png"],
        ["AT-03 — Accès anonyme / publication non autorisée", "Topics et commandes", "mTLS + ACL", "Connexion sans certificat refusée ; publications hors ACL refusées", "Logs broker « not authorized » / TLS failure", "negative-windows.txt ; acl-hardened.txt"],
        ["AT-04 — Usurpation par certificat", "Identité des devices", "PKI + vérification chaîne/nom/usage", "N3/N4/N6/N7 refusés", "Logs TLS broker", "negative-windows.txt ; kali/03-negative-kali.txt"],
        ["AT-05 — Télémétrie forgée", "Intégrité des mesures", "mTLS + ACL d’écriture", "Écriture sur le topic d’un autre device refusée", "Logs ACL ; pas de signature applicative", "spoof-test.csv (vulnérable) ; acl-hardened.txt (sécurisé)"],
    ],
    widths=[1.15, 1.0, 1.15, 1.35, 1.2, 1.15],
)

# 5.5 blocking vs detection
set_para(paras[103],
         "Pour ce projet, le blocage est démontré par le refus TLS (certificat absent, auto-signé, CA inconnue, expiré, mauvais usage) et par le refus ACL des publications/lectures non autorisées. "
         "La détection repose sur les journaux du broker (connexion avec CN, refus ACL, erreurs TLS) et sur les traces côté Kali. Aucun IDS/IPS n’est déployé : la détection est donc limitée à la journalisation et ne doit pas être surestimée.")

# 5.6 evidence prep checkboxes
for i in range(105, 112):
    set_para(paras[i], paras[i].text.replace("☐", "☒"))
set_para(paras[112],
         "La collecte est préparée avec des identifiants P-01 à P-05 (tableau 15). Les horodatages Kali antérieurs à la synchronisation NTP sont signalés comme non fiables ; les preuves définitives sont horodatées après synchronisation.")

# 6 organisation
set_para(paras[115],
         "Protocole retenu : fenêtre de test annoncée, export de configuration disponible, arrêt immédiat en cas d’impact, retour arrière par docker compose down/up, collecte des journaux côté broker et côté Kali, puis classement des preuves par identifiant AT-xx. "
         "Les tests restent limités au réseau host-only 192.168.56.0/24.")

# 7 deliverables checkboxes
for i in range(117, 128):
    set_para(paras[i], paras[i].text.replace("☐", "☒"))
set_para(paras[122], "☒ Snapshot ou sauvegarde réalisé(e), identifié(e) et accompagné(e) de preuves (export de configuration versionné, commit 26ebdcf).")

# 8 self-evaluation intro
set_para(paras[129],
         "Auto-évaluation au 9 novembre 2026. Les cases « Partiel » signalent les écarts assumés : absence de snapshot VM et test de restauration non exécuté. Les autres critères sont conformes.")

# Table 15 evidence IDs
ev = [
    ("☒ Capture ☒ Log ☐ Rapport", "phase5/kali/02-tls-params.nmap ; phase3/kali/06-all-ports.nmap (comparaison)"),
    ("☒ Capture ☒ Log ☐ Rapport", "phase3/vulnerable-mqtt-clear.pcapng ; wireshark-connect-credentials-clear.png"),
    ("☒ Capture ☒ Log ☐ Rapport", "phase4/acl-hardened.txt ; acl-read-hardened.txt"),
    ("☒ Capture ☒ Log ☐ Rapport", "phase5/negative-windows.txt ; kali/03-negative-kali.txt"),
    ("☒ Capture ☒ Log ☐ Rapport", "phase3/spoof-test.csv ; phase4/acl-hardened.txt"),
]
for i, (types, files) in enumerate(ev, start=1):
    set_cell(tables[15].rows[i].cells[2], types)
    set_cell(tables[15].rows[i].cells[3], files)

# Table 16 preparation
t16 = [
    "☒ Oui ☐ Non — référence : commit 26ebdcf + empreintes SHA-256 (tableau 7)",
    "☒ Oui ☐ Non — réseau host-only 192.168.56.0/24, autorisation encadrant",
    "☒ Oui ☐ Non — Kali 192.168.56.101, comptes de test",
    "☒ Oui ☐ Non — Nmap, Wireshark/tshark, OpenSSL, mosquitto clients",
    "☒ Oui ☐ Non — docker logs, broker-secure.log, evidence/",
    "☒ Oui ☐ Non — AT-01 à AT-05",
    "☒ Oui ☐ Non — docker compose down/up, export de configuration",
]
for i, value in enumerate(t16, start=1):
    set_cell(tables[16].rows[i].cells[1], value)

# Table 17 self-evaluation
self_eval = [
    ("☐", "☐", "☒", "Figure 1 + section 1.3"),
    ("☐", "☐", "☒", "60 OK / 0 non confirmé ; 8 refus"),
    ("☐", "☒", "☐", "Export de configuration Git 26ebdcf ; pas de snapshot VM"),
    ("☐", "☒", "☐", "SHA-256 conformes ; restauration non testée"),
    ("☐", "☐", "☒", "Secrets absents ; clés privées non copiées"),
    ("☐", "☐", "☒", "README, docs/, scripts audit/"),
    ("☐", "☐", "☒", "AT-01 à AT-05"),
    ("☐", "☐", "☒", "Refus TLS/ACL + logs broker"),
    ("☐", "☐", "☒", "P-01 à P-05 (tableau 15)"),
]
for i, row in enumerate(self_eval, start=1):
    for j, value in enumerate(row, start=1):
        set_cell(tables[17].rows[i].cells[j], value)

doc.save(str(DOCX))
print("saved", DOCX)
