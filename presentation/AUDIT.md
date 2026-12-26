# Audit du dépôt IoT Security Lab

**Date de l'audit** : 2026-11-08
**État git initial** : `git status --short` → aucun fichier modifié (working tree clean)

## Carte des fichiers (120 fichiers trackés)

### Structure racine
- `README.md` — description du projet
- `requirements.txt` — paho-mqtt==2.2.0
- `.gitignore`, `.gitattributes`

### `reference/` — Architecture de référence (Phase 1)
- `docker-compose.yml` — Mosquitto 2.0, réseau lab-net-ref, port 1883
- `mosquitto/config/mosquitto.conf` — listener 1883, allow_anonymous true

### `vulnerable/` — Architecture volontairement vulnérable (Phase 2)
- `docker-compose.yml` — ports 1883 et 9001 bindés sur 127.0.0.1 et 192.168.56.1
- `mosquitto/config/mosquitto.conf` — no TLS, anonymous, passwd, WebSocket 9001
- `mosquitto/config/acl.conf` — `topic readwrite #` pour tous
- `README.md` — instructions pour recréer le fichier passwd

### `secure/` — Architecture sécurisée (Phase 4)
- `docker-compose.yml` — image pinned 2.0.22, user 1883:1883, read_only, cap_drop ALL, 3 réseaux
- `mosquitto/config/mosquitto.conf` — TLS 8883 only, require_certificate, use_identity_as_username, ACL, max_connections 20, sys_interval 0
- `mosquitto/config/acl.conf` — per-identity (esp32-01, dashboard, admin)
- `pki/gen-ca-server.ps1` — génère CA + certificat serveur EC P-256
- `pki/gen-clients.ps1` — certificats clients per-identity
- `pki/gen-negative-certs.ps1` — certificat expiré pour tests négatifs
- `pki/server-ext.cnf` — SAN localhost, mosquitto-lab, 127.0.0.1, 192.168.56.1
- `pki/client-ext.cnf` — extendedKeyUsage=clientAuth
- `client/Dockerfile` — Python 3.12-slim + paho-mqtt 2.2.0
- `provision.ps1` — copie dans volume Docker, chown 1883, chmod 0600

### `src/` — Clients simulés
- `publisher.py` — ESP32 simulé, telemetry déterministe (seed 42), TLS optionnel
- `subscriber.py` — subscriber avec taux de réception et export CSV

### `audit/` — Scripts d'audit
- `mqtt_tests.sh` — matrice d'accès T1-T6 (Kali)
- `negative_kali.sh` — tests négatifs N1-N5 depuis Kali
- `acl_tests.py` — matrice ACL P1-P7, S1-S7 (mutual TLS)
- `acl_read_tests.py` — tests de livraison R1-R7
- `negative_tests.py` — tests négatifs N6-N8, C1 (Windows)
- `probe.py` — sonde réseau pour tests d'isolation
- `isolation_tests.ps1` — tests I1-I6, C1 (réseaux Docker)

### `docs/` — Documentation
- `phase1-validation.md` — tableau de validation Phase 1
- `phase2-weakness-inventory.md` — inventaire W1-W8
- `phase3-audit-results.md` — résultats d'audit, inventaire W1-W10
- `phase4-countermeasures.md` — contre-mesures W1-W10
- `phase4-network-isolation.md` — segmentation réseau + transposition VLAN
- `phase5-validation.md` — validation fonctionnelle + tests négatifs
- `diagrams/architecture-reference.md` — diagramme Mermaid référence
- `diagrams/architecture-vulnerable.md` — diagramme Mermaid vulnérable

### `evidence/` — Preuves par phase
- `phase1-reference/` — broker.log, 2 runs publisher/subscriber, 2 CSV, pcapng
- `phase2-validation-vulnerable/` — broker.log, 2 runs (anonymous + admin), 2 CSV
- `phase3-audit-vulnerable/` — Nmap (01-06, INTERRUPTED-*), mqtt-summary.txt, spoof-test.csv, 2 screenshots Wireshark, kali/ (access tests, $SYS topics)
- `phase4-secure-build/` — ACL tests (baseline, with-acl, hardened, read-delivery, read-hardened, after-isolation), isolation-tests.txt
- `phase5-validation-secure/` — 2 runs publisher/subscriber, 2 CSV, broker logs, negative-windows.txt, why-N6-N7.txt, kali/ (server-cert-check, tls-params, negative-kali)
- `phase6-audit-secure/` — .gitkeep uniquement (Phase 6 non réalisée)

## Chronologie (git log --oneline)

| Commit   | Phase | Description |
|----------|-------|-------------|
| fdad5c1  | 0     | Structure initiale du projet |
| 2097638  | 1     | Broker de référence Mosquitto (Docker Compose) |
| eea41d4  | 1     | Publisher ESP32 simulé |
| 45ac9bf  | 1     | Subscriber Python avec taux de réception |
| ff98092  | 1     | Validation fonctionnelle (2 runs × 30 cycles) |
| b32d950  | 1     | Table de validation, capture de référence, diagramme |
| a7860c2  | 2     | Configuration volontairement vulnérable du broker |
| d97b8ea  | 2     | Validation fonctionnelle de l'archi vulnérable |
| 9477bae  | 2     | Bind du broker sur localhost et réseau host-only |
| a850319  | 2     | Diagramme d'archi, inventaire W1-W8, note de reproductibilité |
| a744021  | 3     | Capture Wireshark de l'architecture vulnérable |
| e0d8028  | 3     | Déplacement de la capture, régénération du résumé |
| 6f16674  | 3     | Capture Wireshark sur interface host-only (texte clair MQTT) |
| 7e0c4fd  | 3     | Preuves d'audit, tests d'accès, résultats, inventaire mis à jour |
| 8508dbe  | 4     | Script PKI du lab (CA et certificat serveur) |
| d05c35f  | 4     | Fix extensions du certificat serveur (SAN, serverAuth) |
| 1dc98c7  | 4     | Broker TLS-only Mosquitto sur 8883, options TLS dans les clients |
| 660079d  | 4     | TLS mutuel avec certificats clients per-identity |
| c4d4004  | 4     | ACL per-identity et matrice de tests ACL |
| 03bf97c  | 4     | Tests de livraison read-ACL |
| 0adba12  | 4     | Broker durci (image pinned, permissions strictes, restrictions conteneur) |
| 0f16f2c  | 4     | Segmentation réseau Docker (devices/apps/edge) et tests d'isolation |
| da2e1cd  | 4     | Documentation des contre-mesures |
| 0c50e5b  | 5     | Validation fonctionnelle positive de l'architecture sécurisée |
| cb15b4f  | 5     | Tests négatifs (côté Windows) |
| 26ebdcf  | 5     | Table de validation, preuves Kali, checkpoint |

## Résultats clés par phase

### Phase 0 — Structure initiale
- Arborescence créée (reference/, vulnerable/, secure/, src/, audit/, evidence/, docs/, results/)
- **Source** : commit fdad5c1

### Phase 1 — Architecture de référence
- Mosquitto 2.0.22, TCP/1883, anonymous, réseau lab-net-ref
- 2 runs × 30 cycles × 2 topics = 60 messages/run
- Taux de réception : 100.0%, 0 messages invalides
- Reproductibilité : mêmes valeurs (seed 42)
- **Sources** : `docs/phase1-validation.md`, `evidence/phase1-reference/subscriber-run1.log`

### Phase 2 — Architecture vulnérable (inventaire préliminaire)
- Run A (anonymous) : 30/30 × 2 = 100.0%
- Run B (admin/admin) : 30/30 × 2 = 100.0%
- Faiblesses identifiées : W1–W8
- Ports exposés : 1883 (MQTT), 9001 (WebSocket)
- **Sources** : `docs/phase2-weakness-inventory.md`, `evidence/phase2-validation-vulnerable/`

### Phase 3 — Audit de l'architecture vulnérable
- Nmap -p- : 2 ports ouverts (1883, 9001) sur 65 535
- Scan complet en 65.8 secondes
- Credentials admin/admin visibles en clair dans le paquet Connect (frame 87)
- Données télémétriques lisibles sans authentification
- Tests d'accès T1-T6 : seul T3 (mauvais mot de passe) refusé
- Spoof test : telemetry forgée (seq=999, 99.9°) acceptée comme valide
- Faiblesses confirmées : W1-W10 (W9, W10 ajoutées)
- Scans interrompus : INTERRUPTED-02-lab-ports (15 min sans sortie), INTERRUPTED-03-top1000
- Horloge Kali décalée d'~1h avant synchronisation NTP
- **Sources** : `docs/phase3-audit-results.md`, `evidence/phase3-audit-vulnerable/kali/06-all-ports.nmap`, `evidence/phase3-audit-vulnerable/spoof-test.csv`, `evidence/phase3-audit-vulnerable/kali/08-access-tests.txt`, screenshots Wireshark

### Phase 4 — Contre-mesures
- W1 → TLS 8883 only, EC P-256, TLS 1.3 négocié
- W2 → allow_anonymous false, require_certificate true
- W3 → identity = CN du certificat client (pas de mots de passe)
- W4 → ACL per-identity (esp32-01, dashboard, admin), 4 publishes refusés, R1-R7 OK
- W5 → Listeners 1883/9001 supprimés
- W6 → Volume Docker, 1883:1883, mode 0600, read-only filesystem, cap_drop ALL
- W7 → sys_interval 0, R7 : 0 messages $SYS
- W8 → 3 réseaux isolés (lab-devices internal, lab-apps internal, lab-edge)
- W9 → $SYS désactivé (à re-vérifier en Phase 6)
- W10 → TLS mutuel + droits d'écriture per-device
- Tests d'isolation I1-I6 + C1 : tous OK
- **Sources** : `docs/phase4-countermeasures.md`, `docs/phase4-network-isolation.md`, `evidence/phase4-secure-build/`

### Phase 5 — Validation de l'architecture sécurisée
- Fonctionnel : 2 runs × 30 cycles, 100.0% réception, identique à la référence
- TLS vérifié depuis Kali : TLS 1.3, TLS_AES_256_GCM_SHA384, Verification OK
- Suites TLS : toutes notées A par Nmap ; 4 suites CBC restent en TLS 1.2
- Tests négatifs : N1-N8 tous refusés comme prévu
- Nuance : souscription ACL interdite acquittée par le broker mais livraison filtrée
- Variable non définie lors du premier essai dashboard (run 1) → connexion supplémentaire
- Connexion Docker Desktop "unexpected eof" à chaque démarrage → pas une attaque
- **Sources** : `docs/phase5-validation.md`, `evidence/phase5-validation-secure/`

### Phases 6 et 7 — NON RÉALISÉES
- Phase 6 (audit final de l'archi sécurisée) : seul `.gitkeep` dans `evidence/phase6-audit-secure/`
- Phase 7 (comparaison et rapport) : aucun fichier
- W9 "à re-vérifier depuis l'extérieur en Phase 6"

## Incidents et leçons visibles dans le dépôt

1. **Scans Nmap interrompus** : le premier scan -sV -sC sur 3 ports a tourné 15 min sans sortie → interrompu et remplacé par des scans par étapes avec --max-retries 1. Un scan top-1000 aussi interrompu. Fichiers INTERRUPTED-* conservés.
2. **Horloge Kali décalée** : timestamps non fiables avant synchronisation NTP (~11:06 EST). Noté dans context.txt.
3. **Fix certificat serveur** : commit d05c35f corrige les extensions (SAN, serverAuth) après un premier essai sans.
4. **Nuance ACL lecture** : le broker acquitte la souscription même si l'identité n'a pas le droit de lecture ; le filtrage est à la livraison. Découvert et documenté.
5. **Variable non définie** : premier essai dashboard avorté en run 1 → connexion supplémentaire dans les logs broker.
6. **Connexion "unexpected eof"** : Docker Desktop ouvre une connexion TCP à chaque démarrage du broker → fermeture avant le handshake TLS, pas une attaque.

## Éléments non vérifiés

- **W9 (version divulguée)** : la contre-mesure ($SYS désactivé) est implémentée mais le doc note "à re-vérifier depuis l'extérieur en Phase 6 (banner, TLS handshake)" → Phase 6 non réalisée, résultat non vérifié depuis l'extérieur.
- **Comportement des publishes refusés pour clients MQTT 3.1.1** : non testé (noté dans docs/phase5-validation.md).

## Screenshots disponibles (evidence/)

| Fichier | Dimensions | Contenu |
|---------|-----------|---------|
| `evidence/phase3-audit-vulnerable/wireshark-connect-credentials-clear.png` | 1876×961 | Paquet Connect avec admin/admin en clair |
| `evidence/phase3-audit-vulnerable/wireshark-follow-tcp-stream-clear.png` | 1292×828 | Follow TCP stream montrant données MQTT en clair |

## Nombre de fichiers lus : 85+
