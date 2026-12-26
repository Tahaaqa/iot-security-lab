# AUDIT_RAPPORT — audit du dépôt avant rédaction

Date de l'audit : 2026-12-06. Répertoire : racine `iot-security-lab`.
Règles respectées : aucune lecture de `*.key`, `*.srl`, `vulnerable/mosquitto/config/passwd`, `.venv/`, internes de `.git/`.
Les `.pcapng` ont été lus uniquement avec `tshark -r` (comptages).

## 0. État git au démarrage (`git status --short`)

```
 M presentation/AUDIT.md
 M presentation/PLAN.md
?? Etape4_Fiche_evaluation_croisee.docx
?? Rapport_Synthese_IoT_Security_Lab.docx
?? evidence/phase6-audit-secure/dashboard-run.csv
?? presentation/qa/build_report.py
?? presentation/qa/fill_evaluation.py
?? presentation/qa/report_charts/
?? src/dashboard.py
?? src/dashboard_README.md
```
Ces modifications préexistaient au présent travail. Elles ne sont pas touchées. Seul `rapport/` est ajouté.
Remarques : `src/dashboard.py` (tableau de bord web) et `evidence/phase6-audit-secure/dashboard-run.csv` ne sont **pas versionnés**. Le CSV date du 2026-12-06 : il appartient à la re-démonstration, pas à l'audit original.

## 1. Carte des fichiers lus

| Zone | Fichiers lus |
|---|---|
| Docs | README.md, docs/phase1-validation.md, phase2-weakness-inventory.md, phase3-audit-results.md, phase4-countermeasures.md, phase4-network-isolation.md, phase5-validation.md, docs/diagrams/architecture-reference.md, architecture-vulnerable.md, vulnerable/README.md |
| Config | reference/docker-compose.yml, reference/mosquitto/config/mosquitto.conf, vulnerable/docker-compose.yml, vulnerable/mosquitto/config/mosquitto.conf, vulnerable/mosquitto/config/acl.conf, secure/docker-compose.yml, secure/mosquitto/config/mosquitto.conf, secure/mosquitto/config/acl.conf, secure/pki/server-ext.cnf, client-ext.cnf, gen-ca-server.ps1 (diff), gen-clients.ps1, secure/client/Dockerfile, requirements.txt, .gitignore, .gitattributes |
| Code | src/publisher.py (début), src/subscriber.py, src/dashboard.py, audit/mqtt_tests.sh, audit/negative_kali.sh |
| Phase 1 | evidence/phase1-reference/subscriber-run1/2.log, publisher-run1.log, validation-run1/2.csv, received.csv, reference-mqtt.pcapng (tshark) |
| Phase 2 | evidence/phase2-validation-vulnerable/subscriber-runA/B.log, publisher-runA.log, runA/runB CSV (comptage) |
| Phase 3 | kali/context.txt, 01-discovery.nmap, 02a, 02b, 06-all-ports.nmap/.xml, 05-sys-version.txt, 05-sys-topics.txt (comptage), 07-anonymous-iot-sub.txt, 08-access-tests.txt, INTERRUPTED-02/03 .nmap, mqtt-summary.txt, spoof-test.csv, vulnerable-mqtt-clear.pcapng (tshark) |
| Phase 4 | acl-baseline-no-acl.txt, acl-with-acl.txt, acl-hardened.txt, acl-after-isolation.txt, acl-read-delivery.txt, acl-read-hardened.txt, isolation-tests.txt |
| Phase 5 | kali/01-server-cert-check.txt, kali/02-tls-params.nmap, kali/03-negative-kali.txt, negative-windows.txt, why-N6-N7.txt, subscriber-run1/2.log, publisher-run1.log, broker-secure.log (extraits) |
| Phase 6 | kali/context.txt, 01-discovery, 02a, 02b, 04-mqtt-subscribe, 05-version-disclosure.txt, 06-all-ports.nmap/.xml, forged-test.csv, tls-summary*.txt, 2 pcapng (tshark), dashboard-run.csv (non versionné) |
| Images | 5 PNG dans evidence/** et 11 PNG dans `C:\Users\benzo\Videos\iot rapport final` (voir §5) |
| Ancien brouillon | `Rapport_Synthese_IoT_Security_Lab.docx` (non relu en détail : il est traité comme un brouillon, pas comme une source) |

Total : environ 95 fichiers texte/config lus et 16 images ouvertes.

## 2. Chronologie git (date du commit, fuseau +0100)

| Commit | Date | Message |
|---|---|---|
| fdad5c1 | 2026-11-08 11:51 | Phase 0: initial project structure |
| 2097638 | 2026-11-08 14:31 | Phase 1: Mosquitto reference broker (Docker Compose) |
| eea41d4 | 14:35 | Phase 1: simulated ESP32 publisher |
| 45ac9bf | 14:40 | Phase 1: Python subscriber with reception rate |
| ff98092 | 14:46 | Phase 1: functional validation evidence (2 runs x 30 cycles) |
| b32d950 | 14:54 | Phase 1: validation table, reference capture, architecture diagram |
| a7860c2 | 15:00 | Phase 2: deliberately vulnerable broker configuration |
| d97b8ea | 15:16 | Phase 2: functional validation of the vulnerable architecture |
| 9477bae | 15:31 | Phase 2: bind vulnerable broker to localhost and host-only network only |
| a850319 | 15:33 | Phase 2: architecture diagram, weakness inventory, reproducibility note |
| a744021 | 16:22 | Phase 3: Wireshark capture of the vulnerable architecture |
| e0d8028 | 16:25 | Phase 3: move vulnerable capture to phase3 folder, regenerate summary |
| 6f16674 | 19:22 | Phase 3: Wireshark capture on host-only interface (clear text MQTT) |
| 7e0c4fd | 19:30 | Phase 3: audit evidence, access tests, results and updated inventory |
| 8508dbe | 20:07 | Phase 4: lab PKI script (CA and server certificate) |
| d05c35f | 20:13 | Phase 4: fix server certificate extensions (SAN, serverAuth) |
| 1dc98c7 | 20:28 | Phase 4: TLS-only Mosquitto broker on 8883, TLS options in clients |
| 660079d | 20:35 | Phase 4: mutual TLS with per-identity client certificates |
| c4d4004 | 20:43 | Phase 4: per-identity ACLs and ACL test matrix |
| 03bf97c | 20:45 | Phase 4: read-ACL delivery tests |
| 0adba12 | 20:52 | Phase 4: hardened broker (pinned image, strict file perms, container restrictions) |
| 0f16f2c | 21:01 | Phase 4: Docker network segmentation (devices/apps/edge) and isolation tests |
| da2e1cd | 21:04 | Phase 4: countermeasure documentation |
| 0c50e5b | 21:11 | Phase 5: positive functional validation of the secure architecture |
| cb15b4f | 21:19 | Phase 5: negative tests (Windows side) |
| 26ebdcf | 21:22 | Phase 5: validation table, Kali evidence, checkpoint |
| d6dec49 | 2026-11-23 15:54 | phase 6 : validating the arch |
| d0e682c | 2026-11-23 16:22 | Phase 6: add forged telemetry test and Kali audit outputs |

Source : `git log --format='%h %ad %s' --date=iso`. 28 commits.
Le champ auteur contient une adresse e-mail : elle **n'est pas** reprise dans le rapport.

## 3. Résultats par phase (avec source)

### Environnement
- Windows 11, Docker Desktop (WSL2), Mosquitto 2.0.22, Python 3.12.4, paho-mqtt 2.2.0 : `docs/phase1-validation.md`.
- Image : `eclipse-mosquitto:2.0` (référence, vulnérable) ; `eclipse-mosquitto:2.0.22` (sécurisée, tag fixé au commit 0adba12) : `*/docker-compose.yml`, `git log -p secure/docker-compose.yml`. Le digest `sha256:81a6193a…c5b279` est **noté** dans `docs/phase5-validation.md`, mais le compose fixe un **tag**, pas un digest. Le rapport le dit.
- Kali : Nmap 7.991, Wireshark 4.6.9, mosquitto clients 2.1.2, OpenSSL 3.6.5 : `docs/phase3-audit-results.md`, `docs/phase5-validation.md`. PKI : OpenSSL 3.5.9 (conteneur alpine/openssl), EC P-256 : `docs/phase5-validation.md`, `secure/pki/gen-clients.ps1`.
- tshark local : 4.6.9 (`tshark --version`).

### Phase 1 — Référence
- 2 runs x 30 cycles, 30/30 par mesure, taux 100,0 %, 0 invalide : `evidence/phase1-reference/subscriber-run1.log`, `subscriber-run2.log`.
- 60 lignes de données par CSV (61 avec l'en-tête) : `validation-run1.csv`, `validation-run2.csv`. Les fichiers diffèrent sur `rx_time`. Les valeurs sont identiques d'après `docs/phase1-validation.md` (graine fixe, `--seed 42` par défaut dans `src/publisher.py`).
- Capture de référence : 166 trames, 48 MQTT, 20 PUBLISH, tout sur loopback (tshark sur `reference-mqtt.pcapng`).

### Phase 2 — Vulnérable (validation)
- Run A anonyme et run B admin : 30/30 par mesure, 100,0 %, 0 invalide : `evidence/phase2-validation-vulnerable/subscriber-runA.log`, `subscriber-runB.log`.
- Faiblesses W1–W8 : `docs/phase2-weakness-inventory.md`. W9 et W10 ajoutées en phase 3 : `docs/phase3-audit-results.md`.

### Phase 3 — Audit vulnérable (Kali 192.168.56.101 vers 192.168.56.1)
- Découverte : 3 hôtes (.1, .100, .101) : `kali/01-discovery.nmap`.
- Tous les ports TCP : **2 ouverts (1883, 9001)**, 65 533 filtrés, 65,77 s : `kali/06-all-ports.nmap`.
- 8883 filtré : `kali/02a-port-states.nmap`. 9001 répond HTTP 403 : `kali/02b-lab-services.nmap`.
- Version 2.0.22 lue sans authentification : `kali/05-sys-version.txt`.
- Télémétrie lue en anonyme (10 lignes) : `kali/07-anonymous-iot-sub.txt`.
- Matrice d'accès : T1, T2, T4, T5 reçus, T3 refusé (exit 5), T6 lisible : `kali/08-access-tests.txt`.
- admin/admin en clair, trame 87 : `mqtt-summary.txt`, tshark (`mqtt.username` présent à la trame 87 uniquement).
- Capture `vulnerable-mqtt-clear.pcapng` (phase3) : 149 trames, 53 MQTT, **15 PUBLISH au contenu lisible**, 12 SYN de 192.168.56.101 vers 1883 (tshark).
- Télémétrie forgée seq=999, 99.9 acceptée : `spoof-test.csv` (1 ligne de données).
- Scans interrompus : `kali/INTERRUPTED-02-lab-ports.*` (-sV -sC) et `INTERRUPTED-03-top1000.*`.
- Horloge Kali décalée avant synchronisation NTP : `kali/context.txt`, `docs/phase3-audit-results.md`.

### Phase 4 — Contre-mesures
- PKI : CA « IoT Lab Root CA », serveur CN mosquitto-lab, SAN DNS:localhost, DNS:mosquitto-lab, IP:127.0.0.1, IP:192.168.56.1, EC 256, validité 2026-11-08 → 2027-11-08 : `evidence/phase6-audit-secure/kali/02b-lab-services.nmap`, `secure/pki/server-ext.cnf`.
- Clients esp32-01, dashboard, admin (clientAuth) : `secure/pki/gen-clients.ps1`, `client-ext.cnf`.
- ACL : `secure/mosquitto/config/acl.conf`. Sans ACL : P1–P7 tous acceptés (`acl-baseline-no-acl.txt`). Avec ACL : P3, P4, P6, P7 refusés (`acl-hardened.txt`, `acl-after-isolation.txt`). S1–S7 tous « GRANTED ». Lecture R1–R7 conformes (`acl-read-hardened.txt`).
- Isolation : I1–I6 + C1 conformes : `isolation-tests.txt`.
- Durcissement : user 1883:1883, read_only, cap_drop ALL, no-new-privileges, pids_limit 100, mem_limit 128m, max_connections 20, max_packet_size 4096, sys_interval 0 : `secure/docker-compose.yml`, `secure/mosquitto/config/mosquitto.conf`.

### Phase 5 — Validation sécurisée
- 2 runs, 30/30 par mesure, 100,0 %, 0 invalide : `evidence/phase5-validation-secure/subscriber-run1.log`, `subscriber-run2.log`.
- Kali : Verification OK, TLSv1.3, TLS_AES_256_GCM_SHA384, groupe X25519MLKEM768 : `kali/01-server-cert-check.txt`.
- TLS 1.2 et 1.3 uniquement, toutes suites notées A, 4 suites CBC en TLS 1.2 : `kali/02-tls-params.nmap` (compté : AES_256_CBC_SHA384, AES_256_CBC_SHA, AES_128_CBC_SHA256, AES_128_CBC_SHA = 4).
- Négatifs Kali N1–N5 refusés (exit 7, 14, 7, 7, 14) : `kali/03-negative-kali.txt`.
- Windows : C1 connecté ; N6 et N7 refusés ; N8 connecté mais publication refusée : `negative-windows.txt`, `why-N6-N7.txt`.

### Phase 6 — Ré-audit (2026-11-23)
- Tous les ports TCP : **1 ouvert (8883)**, 65 534 filtrés, 65,95 s : `kali/06-all-ports.nmap`.
- 1883 et 9001 filtrés : `kali/02a-port-states.nmap`.
- mqtt-subscribe : « tcp failed » : `kali/04-mqtt-subscribe.nmap`.
- 1883 : exit 124 (délai dépassé) ; TLS sans certificat client : « The connection was lost », exit 7 ; sans CA : « Protocol error », exit 14 : `kali/05-version-disclosure.txt`.
- Capture TLS `secure-mqtt-tls.pcapng` : 129 trames, **0 MQTT décodé**, 67 TLS, 55 enregistrements Application Data, version négociée 0x0304 (TLS 1.3). `secure-mqtt-tls-clientid-rejected.pcapng` : 107 trames, 0 MQTT, 57 TLS, 45 Application Data (tshark).
- `forged-test.csv` : 6 lignes de données légitimes (seq 1–3), **aucune valeur 99.9** (grep). La commande exacte de la tentative de falsification du 23/11 n'est pas conservée dans le dépôt (voir Non vérifié).

### Hachages SHA-256 (calculés le 2026-12-06 avec `sha256sum`)
| Fichier | SHA-256 |
|---|---|
| evidence/phase3-audit-vulnerable/vulnerable-mqtt-clear.pcapng | 9cc6037e9f8dce0b63aca75b50a2f58212a4260462c4d56c7d8044ea368379ac |
| evidence/phase6-audit-secure/secure-mqtt-tls.pcapng | 0b80fb73bcc5d1891b14993ba4a4309f532c14eca8b2138d9fd57f56409403e8 |
| evidence/phase6-audit-secure/secure-mqtt-tls-clientid-rejected.pcapng | d679e985f895d6d01cb13885a028b80be9e65c8e015bc8236ed7a14e087113ac |
| evidence/phase1-reference/reference-mqtt.pcapng | cd328b7c23c78eac038d162ad3143fa5d390553f4ddf775002c933cbe5fef3f5 |
| evidence/phase3-audit-vulnerable/kali/06-all-ports.xml | ef9cbe488f9283aee7ae32adb8a0d9b46d2f0575a247fbab671462db5ecda064 |
| evidence/phase6-audit-secure/kali/06-all-ports.xml | fe1f3daaddee590b8b96121e95e3ee530ee4032ea553f14dbd3c544db18b4e00 |
| evidence/phase3-audit-vulnerable/kali/08-access-tests.txt | 27edcab531a852e5290c4189472d3543bee476a87e4d9d0081d1d9a6885031ff |
| evidence/phase5-validation-secure/kali/03-negative-kali.txt | c7c19849f6beaf3495142703720bbb1e979a1d77bda690a56d2b556d0d5a5721 |
| evidence/phase4-secure-build/acl-hardened.txt | e6a5cc0cde27c7b43644b8f29cb3c170215eed537a33bacad20d10b4afc32b45 |
| evidence/phase4-secure-build/acl-read-hardened.txt | ee5552d982b263d01ab52b34f6d927c97a32c5c9c8166aede858ebe0e71b28da |
| evidence/phase3-audit-vulnerable/spoof-test.csv | a56c99ed98aaf31a19b3afceaa09986ee7b7d20b8dcab94c9e494ee4ae99b59a |
| evidence/phase6-audit-secure/forged-test.csv | ff199dcb06bd03fee871c4ddc2c20ddc561c0e2fd7dff65d249d66e0cd23eaad |
| evidence/phase3-audit-vulnerable/wireshark-connect-credentials-clear.png | 7ad31e70f0e627e932bc3285dbf6873e4e7e5e1f8f976642d7bd58ba5536ecad |

### Horodatages Nmap XML et adresses MAC host-only
| Fichier | `startstr` (horloge Kali, EST) | `start` (epoch) → UTC | MAC de 192.168.56.1 |
|---|---|---|---|
| phase3 kali/06-all-ports.xml | Sun Nov 8 10:04:04 2026 | 1794150244 → 2026-11-08 15:04:04 UTC | 0A:00:27:00:00:0F |
| phase5 kali/02-tls-params.nmap | Sun Nov 8 15:10:56 2026 | — | 0A:00:27:00:00:10 |
| phase6 kali/06-all-ports.xml | Mon Nov 23 08:40:05 2026 | 1795441205 → 2026-11-23 13:40:05 UTC | 0A:00:27:00:00:0E |
| Démo 02a / 03a (capture d'écran) | 2026-12-06 10:00 / 10:18 -0500 | — | 0A:00:27:00:00:11 |

Avertissement : en phase 3, l'horloge Kali était décalée jusqu'à une heure avant la synchronisation NTP (`docs/phase3-audit-results.md`). Les horodatages Kali de la phase 3 ne sont donc pas fiables à l'heure près.

## 4. Incidents visibles (prouvés)
1. Scans Nmap interrompus : `kali/INTERRUPTED-02-lab-ports.*` (-sV -sC, 15 min sans sortie selon `docs/phase3-audit-results.md`), `INTERRUPTED-03-top1000.*`.
2. Bug `server-ext.cnf` : commité **vide** au commit 8508dbe (blob e69de29 = fichier vide), corrigé au commit d05c35f (section `[v3_server]` + option `-extensions v3_server`) : `git show d05c35f`.
3. Capture enregistrée dans le mauvais dossier : a744021 l'ajoute dans `evidence/phase1-reference/`, e0d8028 la recopie dans `phase3-audit-vulnerable/`. La copie de phase 1 reste versionnée : c'est une capture loopback de 149 trames (tshark, première trame 2026-11-08 15:20:20 UTC).
4. Kali : horloge décalée (voir §3).
5. Phase 5 : première tentative du dashboard abandonnée (variable non définie) : `docs/phase5-validation.md`.
6. Docker Desktop provoque des « unexpected eof » au démarrage : `broker-secure.log` lignes 6–7, `docs/phase5-validation.md`. Aussi visible dans la capture DEMO-03a.
7. Phase 6 : commande PowerShell `Move-Item` tapée par erreur dans le terminal Kali (zsh) : `evidence/phase6-audit-secure/Screenshot 2026-11-23 151210.png`.
8. Commit d6dec49 : 1 122 fichiers de `presentation/.venv-build` versionnés par erreur : `git ls-files | grep -c presentation/.venv-build`.
9. Noms de fichiers de captures de démonstration : faute de frappe « vunrable » ; « securisé 3d .png » contient en réalité le clip 3e (voir §5).

**Incidents demandés mais non prouvés :** « subscriber lancé après le publisher » et « accent saisi dans un nom de fichier » : aucune trace dans le dépôt. Seul accent trouvé : les noms « securisé … » du dossier de démonstration, hors dépôt. Ils sont classés **Non vérifié** et ne figurent pas dans le rapport comme incidents.

## 5. Catalogue des captures d'écran

### 5.1 Preuves originales (`evidence/**/*.png`)
| ID | Fichier | Contenu réellement visible | Phase |
|---|---|---|---|
| AT-06-P01 | evidence/phase3-audit-vulnerable/wireshark-connect-credentials-clear.png | Wireshark, « Packet 87 · vulnerable-mqtt-clear.pcapng », 192.168.56.101 → 192.168.56.1:1883, Connect Command, MQTT v3.1.1, User Name: admin, Password: admin, octets hex « admin admin » | 3 |
| AT-06-P02 | evidence/phase3-audit-vulnerable/wireshark-follow-tcp-stream-clear.png | Wireshark, « Packet 38 », 192.168.56.1:1883 → 192.168.56.101, Publish Message, topic iot/esp32-01/temperature, JSON `{"device_id": "ESP32-01", "seq": 2, "temperature": 26.2}` en clair. **Malgré son nom, ce n'est pas une vue « Follow TCP Stream »** mais le détail d'un paquet. | 3 |
| RA-06-P01 | evidence/phase6-audit-secure/Screenshot 2026-11-23 150948.png | Wireshark, « Packet 109 · secure-mqtt-tls.pcapng », 192.168.56.101 → 192.168.56.1:8883, TLSv1.3 Record Layer, Opaque Type Application Data, « Encrypted Application Data: be626ddbe6… » | 6 |
| RA-06-P02 | evidence/phase6-audit-secure/Screenshot 2026-11-23 151035.png | Liste de paquets, filtre « tcp port 8883 », trames 106–129, TLSv1.3 Application Data, Client Hello (SNI=192.168.56.1), Server Hello, RST | 6 |
| RA-04-P01 | evidence/phase6-audit-secure/Screenshot 2026-11-23 151210.png | Terminal Kali (~/audit) : `Move-Item …` tapé par erreur ; boucle de 5 `mosquitto_pub` avec `esp32-01.crt/.key` → « legit publish 1..5 exit: 0 » ; `mosquitto_pub … --cafile ca.crt` sans certificat client → « Error: The connection was lost », « no-cert exit: 7 » ; puis `shred -u ~/audit/esp32-01.key; rm -f ~/audit/esp32-01.crt` | 6 |

Note : RA-04-P01 montre que Kali a **temporairement** reçu le certificat légitime esp32-01 pour générer un trafic TLS légitime à capturer, puis l'a détruit. Ce n'est pas une attaque réussie. Le rapport le dit.

### 5.2 Captures de la re-démonstration (`C:\Users\benzo\Videos\iot rapport final`, 11 fichiers, modifiés le 2026-12-06 entre 16:36 et 16:45)
Disposition constatée : 4 fenêtres. En haut à gauche, le dashboard (navigateur, 127.0.0.1:8080). En haut à droite, la VM pi-sensor. En bas à gauche, la VM Kali. En bas à droite, les journaux du broker **dans Docker Desktop (onglet Logs)**, et non dans un PowerShell `docker logs -f` comme prévu.
Horloges visibles : pi-sensor en UTC ; Kali en EST (-0500) ; dashboard en heure locale (UTC+1) ; journaux broker en epoch Unix (UTC). Toutes concordent (exemple 02c : broker 1796569452 = 15:04:12 UTC, pi-sensor « Dec 6 15:04 », Kali 10:04, dashboard 16:03:28–16:03:31).

| ID | Fichier | Clip | Fenêtres visibles | Commandes / contenu visibles | Date visible | Conformité |
|---|---|---|---|---|---|---|
| DEMO-01-P01 | reference.png | 01 référence | 4 | Dashboard : TEMPÉRATURE 27.0 °C, HUMIDITÉ 64.6 %, courbes 15:21:26–15:21:30. pi-sensor : lignes « [0003]…[0006] OK iot/esp32-01/… » horodatées 2026-12-06T14:21:26–29. Docker Desktop : conteneur **mosquitto-ref**, 1883:1883, « Received PUBLISH from ESP32-01 … Sending PUBLISH to dashboard ». Kali : bureau inactif (9:21). | Dec 6 14:21 (pi), 1796566890 (broker) | **Partielle** : les commandes `docker compose`, `dashboard.py`, `publisher.py` et le taux de réception ne sont pas visibles ; les journaux sont dans Docker Desktop, pas `docker logs -f`. |
| DEMO-02a-P01 | vunrable 2a .png | 02a scan | 4 | Kali : `sudo nmap -sS -n -p 1883,8883,9001 192.168.56.1` → 1883 open, 8883 filtered, 9001 open, MAC 0A:00:27:00:00:11, 1,42 s. Dashboard : localhost:1883, Connecté, TLS inactif, 0 message, « En attente de données du broker... ». Broker mosquitto-vuln. | 2026-12-06 10:00 -0500 | **Conforme** |
| DEMO-02b-P01 | vunrable 2b.png | 02b écoute | 4 | Kali : `mosquitto_sub -h 192.168.56.1 -t 'iot/#' -v -W 10` → télémétrie seq 8–10 sans identifiants. pi-sensor publie seq 7–10. Broker : « Sending PUBLISH to auto-2F2881EE-… » (client à identifiant auto-généré). Dashboard : table des derniers messages. | Dec 6 15:02 (pi), Kali 10:02 | **Conforme** (la ligne de connexion anonyme n'est pas visible, seule la livraison au client auto-… l'est) |
| DEMO-02c-P01 | vunrable 2c.png | 02c version | 4 | Kali : `mosquitto_sub -h 192.168.56.1 -t '$SYS/broker/version' -C 1 -W 5` → « mosquitto version 2.0.22 ». Broker : « New connection from 172.23.0.1:53392 … auto-903FA10A-… $SYS/broker/version … disconnected ». | Dec 6 15:04, Kali 10:04 | **Conforme**. L'IP source vue par le broker est la passerelle Docker 172.23.0.1, pas 192.168.56.101 (port publié par Docker Desktop). |
| DEMO-02d-P01 | vunrable 2d.png | 02d identifiants | 4 | Kali : Wireshark « Packet 454 · eth1 », User Name: admin, Password: admin, octets « admin admin ». Dashboard 27.2 °C / 59.9 %. | Dec 6 15:11, Kali 10:11 | **Partielle** : la commande `mosquitto_pub -u admin -P admin` et les filtres Wireshark ne sont pas visibles. |
| DEMO-02e-P01 | vunrable 2e.png | 02e falsification | 4 | Kali : `mosquitto_pub -h 192.168.56.1 -t iot/esp32-01/temperature -m '{"device_id": "ESP32-01", "seq": 999, "temperature": 99.9, "timestamp": "2026-12-06T12:00:00"}'`. Dashboard : pic net sur la courbe de température (axe jusqu'à 107.3, autres points vers 26–28), dernière valeur 28.2 °C. | Dec 6 15:16, Kali 10:16 | **Conforme** (la valeur 99.9 se lit sur la commande ; sur la courbe, seul le pic est visible, sans étiquette numérique) |
| DEMO-03a-P01 | securisé 3a.png | 03a scan | 4 | Kali : même nmap → 1883 filtered, 8883 open, 9001 filtered, MAC …:11. Dashboard : localhost:8883, Connecté, TLS actif, TLSv1.3, TLS_AES_256_GCM_SHA384, identité « dashboard (CN du certificat dashboard.crt) ». pi-sensor : `~/venv/bin/python ~/publisher.py --host 192.168.56.1 --port 8883 --cafile ~/ca.crt --certfile ~/esp32-01.crt --keyfile ~/esp32-01.key --count 60 --interval 1` (saisie). Broker mosquitto-secure : « unexpected eof while reading » puis « New client connected … as dashboard (… u'dashboard') ». | 2026-12-06 10:18 -0500, pi 15:18 | **Conforme** |
| DEMO-03b-P01 | securisé 3b.png | 03b MQTT clair | 4 | Kali : `timeout 8 mosquitto_sub -h 192.168.56.1 -p 1883 -t 'iot/#' -W 5 \|\| echo "ECHEC : aucune connexion possible sur 1883 (exit: $?)"` → « ECHEC : aucune connexion possible sur 1883 (exit: 124) ». Dashboard et pi-sensor continuent (seq 12–15). | Dec 6 15:23, Kali 10:23 | **Conforme**. Comportement observé : **délai dépassé** (exit 124), pas un refus explicite. |
| DEMO-03c-P01 | securisé 3c.png | 03c sans certificat client | 4 | Kali : `mosquitto_sub -h 192.168.56.1 -p 8883 --cafile ~/audit/ca.crt -t 'iot/#' -W 5; echo "exit: $?"` → « Error: The connection was lost », « exit: 7 ». Broker : « New connection from 172.21.0.1:48274 on port 8883 », « OpenSSL Error[0]: error:0A0000C7:SSL routines::peer did not return a certificate », « Client <unknown> disconnected: Protocol error. ». Dashboard : TLSv1.3, 0 message à cet instant (le run pi-sensor s'était arrêté à seq 60, 15:26:55). | Dec 6 15:29, Kali 10:29 | **Conforme** |
| DEMO-03d-P01 | securisé 3d.png | 03d falsification | 4 | Kali (/tmp) : `openssl req -x509 -newkey ec … -subj "/CN=esp32-01" -days 1`, puis `mosquitto_pub … --cert self.crt --key self.key -t iot/esp32-01/temperature -m '{… "seq": 999, "temperature": 99.9 …}'; echo "exit: $?"` → « Error: The connection was lost », « exit: 7 ». Broker (surligné) : « New connection from 172.21.0.1:58326 », « error:0A000086:SSL routines::certificate verify failed », « Client <unknown> disconnected: Protocol error. ». Dashboard : température 27.3 °C, axe 26.1–28.4, aucun pic. | Dec 6 15:30, Kali 10:30 | **Conforme** |
| DEMO-03e-P01 | securisé 3d .png (nom trompeur) | 03e Wireshark | 4 | Kali : Wireshark « Capturing from eth1 », filtre d'affichage `mqtt`, liste vide. Dashboard 27.8 °C / 63.1 %, pi-sensor publie seq 9–12. | Dec 6 15:33, Kali 10:33 | **Partielle** : le filtre de capture `tcp port 8883`, le nombre de paquets capturés et la présence de trafic TLS ne sont pas visibles. Une liste vide ne prouve pas à elle seule le chiffrement (Kali ne voit pas forcément le trafic pi-sensor ↔ hôte). |

Clips sans capture : aucun (11 images pour 11 clips, la 3e étant nommée « 3d »). Durée des clips : inconnue (vidéos indisponibles).
Les originaux ne sont pas modifiés. Des copies redimensionnées sont produites dans `rapport/figures/`.

### 5.3 Correspondance démo ↔ preuve originale
| Démo | Preuve originale |
|---|---|
| DEMO-01 | evidence/phase1-reference/subscriber-run1.log (référence, sur l'hôte) |
| DEMO-02a | AT-01 : phase3 kali/02a-port-states.nmap |
| DEMO-02b | AT-06 / AT-04 : phase3 kali/07-anonymous-iot-sub.txt |
| DEMO-02c | AT-01 : phase3 kali/05-sys-version.txt (W9) |
| DEMO-02d | AT-06-P01 : wireshark-connect-credentials-clear.png |
| DEMO-02e | AT-04 : phase3 spoof-test.csv |
| DEMO-03a | RA-01 : phase6 kali/02a-port-states.nmap |
| DEMO-03b | RA-01 : phase6 kali/05-version-disclosure.txt (exit 124) |
| DEMO-03c | N1 : phase5 kali/03-negative-kali.txt ; phase6 kali/05-version-disclosure.txt (exit 7) |
| DEMO-03d | N3 : phase5 kali/03-negative-kali.txt ; phase6 forged-test.csv |
| DEMO-03e | RA-06-P01/P02 : phase6 screenshots, secure-mqtt-tls.pcapng |

## 6. Faits sur la simulation
- Aucun ESP32 ni Raspberry Pi physique (`docs/phase1-validation.md`, `docs/phase2-weakness-inventory.md`).
- Audit original (8 et 23/11) : le publisher tournait **sur l'hôte Windows** (`localhost`, logs « Connected to localhost:1883 » ; `docs/phase3-audit-results.md` : « Legitimate clients run on the same PC as the broker »). Seul Kali était une machine séparée.
- Re-démonstration (6/12) : le capteur tourne sur une **VM Ubuntu séparée « pi-sensor »** (visible dans DEMO-01, 02b, 03a–03e) et publie vers 192.168.56.1. Le décalage d'une heure entre `rx_time` et `msg_timestamp` dans `dashboard-run.csv` concorde avec une horloge pi-sensor en UTC.
- Émulation ARM64 du broker : **aucune preuve**. Docs : « no ARM hardware emulation ».

## 7. Non vérifié / incertain
1. Émulation ARM64 : non. Le rapport dit que le broker est un conteneur x86-64 standard (Docker Desktop). Il ne prétend pas à une émulation.
2. Durée des 11 clips vidéo : inconnue.
3. DEMO-01 : commandes de lancement et taux de réception non visibles.
4. DEMO-02d : commande `mosquitto_pub -u admin -P admin` et filtres Wireshark non visibles.
5. DEMO-03e : filtre de capture, comptage et nature du trafic capturé non visibles.
6. Pré-vérifications `openssl s_client … Verify return code: 0 (ok)` et `hostname; date -u; ip -br a` : **absentes** des captures de démonstration. L'équivalent original existe : `phase5 kali/01-server-cert-check.txt` (Verification: OK).
7. Commande exacte de la tentative de falsification du 2026-11-23 (forged-test.csv) : non conservée ; seul le résultat (aucune ligne 99.9) l'est.
8. Incidents « subscriber lancé après le publisher » et « accent dans un nom de fichier » : aucune trace dans le dépôt.
9. AT-02 (tentatives répétées) : seul T3 (un mauvais mot de passe, exit 5) existe. Aucune série répétée ni mesure de limitation : **partiel**.
10. Date de formalisation de la fiche de périmètre : faite dans ce rapport, le 2026-12-06 (après les tests).
11. Le digest de l'image est documenté, mais le compose utilise le tag `2.0.22`.
