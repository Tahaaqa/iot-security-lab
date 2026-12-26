from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT

PATH = Path(r"C:\Users\benzo\Documents\iot-security-lab\Etape4_Fiche_evaluation_croisee.docx")
doc = Document(PATH)

def set_para(index, text):
    p = doc.paragraphs[index]
    style = p.style
    p.text = text
    p.style = style
    for r in p.runs:
        r.font.name = "Calibri"
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(35, 45, 55)

def set_cell(ti, ri, ci, text, bold=False):
    cell = doc.tables[ti].rows[ri].cells[ci]
    cell.text = text
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for p in cell.paragraphs:
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
        for r in p.runs:
            r.font.name = "Calibri"
            r.font.size = Pt(8.5)
            r.font.bold = bold
            r.font.color.rgb = RGBColor(35, 45, 55)

set_cell(0, 0, 1, "Sujet : IoT / Communications chiffrées — projet IoT Security Lab")
set_cell(0, 1, 1, "☒ Serveur Web  ☐ Réseau local  ☐ Authentification  ☐ Base de données / ☐ Poste de travail  ☒ IoT  ☐ Wi-Fi  ☒ Communications chiffrées")
set_cell(0, 2, 1, "IoT Security Lab — projet individuel (équipe d’un étudiant)")
set_cell(0, 3, 1, "Auto-évaluation interne : les preuves versionnées du dépôt sont utilisées comme grille de contrôle (aucune équipe externe disponible).")
set_cell(0, 4, 1, "Broker Mosquitto 2.0.22 — 192.168.56.1:8883 (mTLS), topics iot/+/temperature, iot/+/humidity, iot/+/command.")
set_cell(0, 5, 1, "Scénario prioritaire : usurpation d’identité MQTT et injection de télémétrie forgée (seq=999, 99.9).\nCampagne complète : 5 scénarios — trafic clair, anonymat, usurpation de certificat, ACL, reconnaissance/version.")

set_cell(1, 1, 1, "☐ Obtenir un accès  ☒ Lire / modifier des données  ☐ Interrompre un service / ☒ Usurper une identité  ☐ Intercepter une communication  ☒ Autre : injecter une fausse mesure capteur.")
set_cell(1, 2, 1, "Topic iot/esp32-01/temperature et identité MQTT esp32-01 ; broker sécurisé 192.168.56.1:8883. Cible secondaire : décision métier fondée sur la télémétrie.")
set_cell(1, 3, 1, "Architecture vulnérable : anonymat accepté (W2), compte faible (W3), ACL joker # (W4), absence de mTLS et de signature applicative (W10).\nUn certificat auto-signé ou une session sans certificat doit être refusé après correction.")
set_cell(1, 4, 1, "Position : machine Kali 192.168.56.101 sur réseau host-only ; accès TCP à 192.168.56.1:8883 ; service actif ; CA du lab et certificat serveur disponibles ; aucun compte mot de passe nécessaire.")
set_cell(1, 5, 1, "☐ Confidentialité  ☒ Intégrité  ☐ Disponibilité  ☒ Traçabilité / contrôle d’accès / Préciser : une valeur 99.9 forgée était acceptée comme valide en phase 3, entraînant un risque de décision erronée.")

set_cell(2, 1, 1, "Source : Kali 192.168.56.101. Cible : hôte 192.168.56.1, port 8883. Service : Mosquitto 2.0.22 en Docker. Identités de test par certificat : esp32-01, dashboard, admin. Aucun compte mot de passe.")
set_cell(2, 2, 1, "OpenSSL 3.6.5 (certificat EC P-256 auto-signé CN=esp32-01), mosquitto_pub/mosquitto_sub 2.1.2, --cafile ~/audit/ca.crt ; Nmap 7.991 pour la reconnaissance ; Wireshark 4.6.9 pour les captures.")
set_cell(2, 3, 1, "1. Générer self.crt / self.key auto-signés avec CN=esp32-01.\n2. Préparer MSG : device_id ESP32-01, seq=999, temperature=99.9, timestamp 2026-11-23T12:00:00.\n3. Publier avec --cert self.crt --key self.key sur iot/esp32-01/temperature.\n4. Répéter sans certificat client.\n5. Comparer avec la phase 3 où seq=999 était accepté.")
set_cell(2, 4, 1, "Sauvegarde disponible ? ☒ Oui  ☐ Non   Test non destructif ? ☒ Oui  ☐ Non\nCondition d’arrêt : arrêt immédiat si le broker devient indisponible ; aucun système réel ; laboratoire isolé ; fenêtre de test planifiée.")
set_cell(2, 5, 1, "☒ Pare-feu / filtrage  ☐ WAF  ☐ MFA  ☒ ACL  ☐ IDS-IPS  ☐ EDR  ☒ TLS (mTLS)  ☒ journalisation  ☐ autre\nMécanismes : require_certificate true, use_identity_as_username true, acl.conf, broker-secure.log.")

set_cell(3, 1, 1, "Connexion refusée : « Error: The connection was lost », exit 7 pour le certificat auto-signé et pour l’absence de certificat. Aucune session MQTT n’est établie, donc aucune publication n’est livrée.")
set_cell(3, 2, 1, "Événement horodaté dans broker-secure.log / broker-secure-final.log : échec de handshake, certificat non vérifié ou absent. La preuve de blocage est la fin de session TLS avant tout échange MQTT, pas seulement une alerte.")
set_cell(3, 3, 1, "Sortie Kali complète (section 8.1 du rapport), secure-mqtt-tls-clientid-rejected.pcapng, tls-summary-clientid-rejected.txt, broker-secure-final.log, Screenshot 2026-11-23 151210.png.")
set_cell(3, 4, 1, "Si une session avait été acceptée : vérifier require_certificate true, la CA référencée par --cafile, et l’ACL esp32-01 en écriture sur son seul topic ; puis rejouer le test. Mesure complémentaire : signature HMAC applicative des messages.")

set_cell(4, 0, 0, "Équipe évaluatrice : auto-évaluation interne")
set_cell(4, 0, 1, "Équipe évaluée : IoT Security Lab")
set_cell(4, 1, 0, "Nom / sujet : IoT Security Lab — sécurité MQTT")
set_cell(4, 1, 1, "Scénario présenté : usurpation d’identité / télémétrie forgée")
set_cell(4, 2, 0, "Membres : réalisateur du projet (équipe d’un étudiant)")
set_cell(4, 2, 1, "Preuves : phase 3 vs phase 6, sortie Kali, pcap, logs")

criteria = [
    "☒ 2 — W10 identifié en phase 3 et traité en phase 4.",
    "☒ 2 — objectif, topic cible et impact documentés en Fiche 1.",
    "☒ 2 — W2/W3/W4/W10 expliqués et rejoués avec la même charge utile.",
    "☒ 2 — commandes reproductibles, laboratoire isolé, test non destructif.",
    "☒ 2 — mTLS, ACL et journalisation identifiés et vérifiés.",
    "☒ 2 — exit 7 = blocage ; logs broker = détection ; les deux sont distingués.",
    "☒ 2 — pcap, logs et sortie console archivés ; HMAC proposé comme amélioration.",
]
for i, txt in enumerate(criteria, start=1):
    set_cell(5, i, 2, txt)

set_cell(6, 1, 0, "1. Chaîne de preuves complète : seq=999 accepté en phase 3 puis refusé en phase 6 (exit 7).\n2. Reproductibilité : commandes OpenSSL et mosquitto_pub fournies avec sortie brute.\n3. Distinction claire entre blocage (handshake échoué) et détection (logs broker).")
set_cell(6, 1, 1, "1. forged-test.csv ne contient que seq=1..3 : il sert de contrôle légitime, pas de preuve du refus.\n2. Aucune équipe évaluatrice externe : les scores sont une auto-évaluation formative.\n3. Préciser que le certificat auto-signé est rejeté car il n’est pas signé par la CA du lab.")

set_cell(7, 1, 0, "Ajouter une signature HMAC applicative par message et une procédure CRL/OCSP pour couvrir le vol d’un certificat valide.")
set_cell(7, 1, 1, "Comment révoquer un certificat compromis sans redéployer toute la CA ? (CRL/OCSP non implémenté dans le laboratoire.)")

set_cell(8, 1, 1, "IoT Security Lab — projet individuel")
set_cell(8, 2, 1, "Usurpation d’identité MQTT et injection de télémétrie forgée (seq=999, 99.9).")
set_cell(8, 3, 1, "Conserver la sortie Kali brute comme preuve principale ; classer forged-test.csv comme contrôle légitime uniquement ; documenter la cause technique du refus (certificat non signé par la CA).")
set_cell(8, 4, 1, "Attribuer un score officiel externe : non retenu, aucun autre groupe n’a participé à la séance. L’évaluation reste formative et fondée sur les preuves du dépôt.")

set_cell(9, 1, 0, "Ajouter une signature HMAC par message")
set_cell(9, 1, 1, "Réalisateur")
set_cell(9, 1, 2, "Phase 7 — recommandation P1")
set_cell(9, 1, 3, "☒ À faire  ☐ Fait")
set_cell(9, 2, 0, "Mettre en place CRL / OCSP")
set_cell(9, 2, 1, "Réalisateur")
set_cell(9, 2, 2, "Phase 7 — recommandation P1")
set_cell(9, 2, 3, "☒ À faire  ☐ Fait")
set_cell(9, 3, 0, "Intégrer la sortie Kali de refus dans le rapport final et l’index des preuves")
set_cell(9, 3, 1, "Réalisateur")
set_cell(9, 3, 2, "Rapport final — fait")
set_cell(9, 3, 3, "☐ À faire  ☒ Fait")

set_cell(10, 1, 1, "W10 — absence d’intégrité et d’authenticité des messages (seq=999 accepté en phase 3).")
set_cell(10, 2, 1, "Sortie Kali avec exit 7 + secure-mqtt-tls-clientid-rejected.pcapng + broker-secure-final.log.")
set_cell(10, 3, 1, "Implémenter la signature applicative (HMAC) et la révocation (CRL/OCSP) en phase 7.")

set_para(16, "Total indicatif : ☒ 14 / 14. Ce total sert à repérer les points à améliorer ; il ne constitue pas la note officielle du projet.")
set_para(18, "☒  Pourquoi avez-vous choisi cette attaque plutôt qu’une autre ? Parce qu’elle montre à la fois l’échec de la phase 3 (seq=999 accepté) et la réussite des contremesures mTLS/ACL en phase 6, avec une preuve directe et horodatée.")
set_para(19, "☒  Quelle vulnérabilité précise permettrait à l’attaque de réussir ? En vulnérable : anonymat (W2), compte faible (W3), ACL # (W4) et absence de mTLS/signature (W10). En sécurisé : le rejet vient du certificat auto-signé hors CA et de l’absence de certificat client.")
set_para(20, "☒  Comment savez-vous que le résultat observé vient de votre mécanisme de sécurité ? La session s’arrête avant tout échange MQTT (exit 7). Le même message et la même destination ont été acceptés en phase 3 ; seule la configuration de sécurité a changé. Les logs broker corrélatent l’échec de handshake.")
set_para(21, "☒  Quelle différence faites-vous entre attaque bloquée et attaque détectée ? Bloquée : aucune publication n’est livrée (connexion refusée). Détectée : un événement est journalisé. Ici les deux sont présents, mais la preuve de blocage est l’absence de session MQTT, pas la seule alerte.")
set_para(22, "☒  Quelle preuve montrerez-vous dans le rapport final ? La sortie Kali brute (section 8.1), la Figure 6, le pcap secure-mqtt-tls-clientid-rejected.pcapng, tls-summary-clientid-rejected.txt et broker-secure-final.log.")
set_para(24, "Points forts du scénario :")
set_para(25, "1. Reproductibilité : commandes OpenSSL et mosquitto_pub fournies avec sortie complète (exit 7).")
set_para(26, "2. Traçabilité : comparaison directe phase 3 (acceptation) / phase 6 (refus) avec références de preuves exactes.")
set_para(27, "3. Distinction méthodologique entre blocage (handshake échoué) et détection (logs broker).")
set_para(28, "Points à clarifier ou corriger :")
set_para(29, "1. Le fichier forged-test.csv contient uniquement seq=1..3 ; il ne prouve pas le refus de seq=999.")
set_para(30, "2. Aucune équipe évaluatrice externe n’a participé : les scores sont une auto-évaluation formative.")
set_para(31, "3. Préciser que le certificat auto-signé est rejeté parce qu’il n’est pas signé par la CA du laboratoire.")
set_para(32, "4. Compléter le pcap clientid-rejected par un résumé tshark si l’outil est disponible.")
set_para(33, "Recommandation prioritaire : ajouter une signature HMAC applicative et une CRL/OCSP pour couvrir le vol d’un certificat valide.")
set_para(39, "1. Ajouter une signature HMAC par message côté producteur et une vérification côté broker/abonné.\n2. Documenter et tester une procédure de révocation CRL/OCSP.\n3. Exécuter tous les conteneurs en non root et reproduire sur VLAN physiques (recommandations P1/P2 du rapport de synthèse).")
set_para(41, "Le scénario est complet et solidement prouvé : objectif, cible, vulnérabilité, méthode, protection attendue, résultats, preuves et limites sont documentés. Score formatif interne : 14/14. Point de vigilance : distinguer la preuve de blocage (sortie Kali) du fichier de contrôle légitime (forged-test.csv).")
set_para(42, "Livrables à remettre à l’enseignant / au formateur")
set_para(52, "Document complété à partir des preuves versionnées du dépôt IoT Security Lab (commits d6dec49 et d0e682c) et du rapport de synthèse final.")

doc.save(PATH)
print(f"SAVED: {PATH}")
print(f"SIZE: {PATH.stat().st_size}")
