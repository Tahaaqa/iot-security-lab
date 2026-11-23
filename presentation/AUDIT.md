# AUDIT — IoT Security Lab (lecture seule)

Date de l'audit : 2026-11-08. Racine : `C:\Users\benzo\Documents\iot-security-lab`.
`pwd` confirmé, `reference/`, `vulnerable/`, `secure/` présents.

## État Git au début de l'audit

`git status --short` : **aucune sortie** (arbre de travail propre, aucun fichier suivi modifié).
`git log --oneline` : 26 commits, du 2026-11-08, Phase 0 → Phase 5.

## Carte des fichiers (lecture seule)

| Zone | Contenu utile | Rôle |
|---|---|---|
| `README.md` | présentation des dossiers | contexte |
| `docs/phase1-validation.md` | tableau de validation référence | Phase 1 |
| `docs/phase2-weakness-inventory.md` | inventaire W1–W8 (provisoire) | Phase 2 |
| `docs/phase3-audit-results.md` | résultats d'audit, W1–W10 | Phase 3 |
| `docs/phase4-countermeasures.md` | contre-mesures W1–W10 | Phase 4 |
| `docs/phase4-network-isolation.md` | segmentation Docker / VLAN | Phase 4 |
| `docs/phase5-validation.md` | validation fonctionnelle + négative | Phase 5 |
| `docs/diagrams/architecture-reference.md` | diagramme référence (Mermaid) | Phase 1 |
| `docs/diagrams/architecture-vulnerable.md` | diagramme vulnérable (Mermaid) | Phase 2 |
| `reference/docker-compose.yml`, `reference/mosquitto/config/mosquitto.conf` | broker 1883 anonyme | Phase 1 |
| `vulnerable/docker-compose.yml`, `vulnerable/mosquitto/config/mosquitto.conf`, `acl.conf`, `README.md` | 1883 + WS 9001, anonyme, admin/admin, ACL `#` | Phase 2 |
| `secure/docker-compose.yml`, `secure/mosquitto/config/mosquitto.conf`, `acl.conf` | TLS 8883, mTLS, ACL par identité, durcissement, 3 réseaux | Phase 4 |
| `secure/provision.ps1`, `secure/pki/*.ps1`, `secure/pki/*-ext.cnf` | PKI, SAN, EKU, permissions 0600 | Phase 4 |
| `secure/client/Dockerfile` | client Python 3.12 + paho-mqtt 2.2.0 | Phase 4 |
| `src/publisher.py`, `src/subscriber.py` | ESP32 simulé, abonné + taux de réception | Phases 1–5 |
| `audit/mqtt_tests.sh`, `audit/negative_kali.sh`, `audit/probe.py`, `audit/acl_tests.py`, `audit/acl_read_tests.py`, `audit/isolation_tests.ps1`, `audit/negative_tests.py` | scripts de test | Phases 3–5 |
| `evidence/**` | logs, CSV, sorties Nmap, captures texte, 2 PNG | preuves |
| `evidence/phase6-audit-secure/.gitkeep` | dossier vide | Phase 6 non commencée |
| `results/` | vide | Phase 7 non commencée |

## Chronologie (`git log --oneline`, du plus ancien au plus récent)

1. `fdad5c1` Phase 0 : structure initiale.
2. `2097638` Phase 1 : broker Mosquitto de référence (Docker Compose).
3. `eea41d4` Phase 1 : ESP32 simulé (publisher).
4. `45ac9bf` Phase 1 : abonné Python avec taux de réception.
5. `ff98092` Phase 1 : preuves de validation (2 runs × 30 cycles).
6. `b32d950` Phase 1 : tableau de validation, capture de référence, diagramme.
7. `a7860c2` Phase 2 : configuration volontairement vulnérable.
8. `d97b8ea` Phase 2 : validation fonctionnelle de la architecture vulnérable.
9. `9477bae` Phase 2 : broker vulnérable lié à localhost + réseau host-only.
10. `a850319` Phase 2 : diagramme, inventaire des faiblesses, note de reproductibilité.
11. `a744021` Phase 3 : capture Wireshark de l'architecture vulnérable.
12. `e0d8028` Phase 3 : déplacement de la capture, régénération du résumé.
13. `6f16674` Phase 3 : capture Wireshark sur l'interface host-only (MQTT en clair).
14. `7e0c4fd` Phase 3 : preuves d'audit, tests d'accès, résultats, inventaire mis à jour.
15. `8508dbe` Phase 4 : script PKI (CA + certificat serveur).
16. `d05c35f` Phase 4 : correction des extensions serveur (SAN, serverAuth).
17. `1dc98c7` Phase 4 : broker TLS seul sur 8883, options TLS clients.
18. `660079d` Phase 4 : TLS mutuel avec certificats clients par identité.
19. `c4d4004` Phase 4 : ACL par identité et matrice de tests ACL.
20. `03bf97c` Phase 4 : tests de livraison en lecture (read-ACL).
21. `0adba12` Phase 4 : broker durci (image épinglée, permissions strictes, restrictions conteneur).
22. `0f16f2c` Phase 4 : segmentation réseau Docker (devices/apps/edge) + tests d'isolation.
23. `da2e1cd` Phase 4 : documentation des contre-mesures.
24. `0c50e5b` Phase 5 : validation fonctionnelle positive de l'architecture sécurisée.
25. `cb15b4f` Phase 5 : tests négatifs (côté Windows).
26. `26ebdcf` Phase 5 : tableau de validation, preuves Kali, checkpoint.

## Ce qui a été construit, par phase

### Phase 0 — structure
Arborescence `reference/`, `vulnerable/`, `secure/`, `src/`, `audit/`, `evidence/`, `results/`, `docs/`.
Source : `README.md`, `git log`.

### Phase 1 — architecture de référence
Broker Mosquitto 2.0.22, listener 1883, anonyme, un seul réseau `lab-net-ref`.
ESP32 simulé (`src/publisher.py`) publiant `iot/esp32-01/temperature` et `.../humidity`, 30 cycles, QoS 1, seed 42.
Abonné (`src/subscriber.py`) sur `iot/+/temperature` et `iot/+/humidity`, calcule le taux de réception.
Résultats : 30/30 par métrique, 100,0 %, 0 message invalide, 2 runs identiques.
Sources : `docs/phase1-validation.md`, `reference/docker-compose.yml`, `reference/mosquitto/config/mosquitto.conf`, `src/publisher.py`, `src/subscriber.py`, `evidence/phase1-reference/subscriber-run1.log`, `subscriber-run2.log`, `validation-run1.csv`, `validation-run2.csv`.

### Phase 2 — architecture volontairement vulnérable
Broker 1883 en clair + WebSocket 9001, `allow_anonymous true`, compte `admin/admin`, ACL `topic readwrite #` et `topic read $SYS/#`, fichiers de config lisibles (avertissements au démarrage).
Validation fonctionnelle : réception 100 % en anonyme (run A) et en admin/admin (run B).
Sources : `docs/phase2-weakness-inventory.md`, `vulnerable/docker-compose.yml`, `vulnerable/mosquitto/config/mosquitto.conf`, `vulnerable/mosquitto/config/acl.conf`, `vulnerable/README.md`, `evidence/phase2-validation-vulnerable/broker.log`, `subscriber-runA.log`, `subscriber-runB.log`, `runA-anonymous.csv`, `runB-admin.csv`.

### Phase 3 — audit de la architecture vulnérable
- Découverte : 3 hôtes `192.168.56.1`, `.100`, `.101`.
- Scan tous ports : **2 ports TCP ouverts sur 65 535** (1883, 9001), 65 533 filtrés, 65,8 s.
- 8883 filtré ; 9001 répond en HTTP (403 hors WebSocket).
- Version 2.0.22 lue sans identifiants via `$SYS`.
- Télémétrie ESP32-01 lue sans identifiants.
- Identifiants `admin/admin` visibles en clair dans le paquet Connect (frame 87) et dans le flux TCP.
- Matrice d'accès : T1, T2, T4, T5 reçus ; T3 (mauvais mot de passe) refusé ; T6 `$SYS` lisible.
- Télémétrie forgée `seq=999`, `99.9` acceptée, 0 invalide.
- Inventaire final W1–W10.
Sources : `docs/phase3-audit-results.md`, `evidence/phase3-audit-vulnerable/mqtt-summary.txt`, `spoof-test.csv`, `kali/01-discovery.nmap`, `kali/02a-port-states.nmap`, `kali/05-sys-version.txt`, `kali/05-sys-topics.txt`, `kali/06-all-ports.nmap`, `kali/08-access-tests.txt`, `wireshark-connect-credentials-clear.png`, `wireshark-follow-tcp-stream-clear.png`.

### Phase 4 — contre-mesures
- PKI locale : CA racine « IoT Lab Root CA », certificat serveur EC P-256 `mosquitto-lab` avec SAN (localhost, mosquitto-lab, 127.0.0.1, 192.168.56.1) et EKU serverAuth ; certificats clients `esp32-01`, `dashboard`, `admin` avec EKU clientAuth.
- Broker TLS seul sur 8883, `require_certificate true`, `use_identity_as_username true`, `allow_anonymous false`.
- ACL par identité (esp32-01 écrit ses 2 topics et lit sa commande ; dashboard lit `iot/+/temperature|humidity` ; admin écrit `iot/+/command`).
- Durcissement : image `eclipse-mosquitto:2.0.22` épinglée, user 1883, volume read-only, `read_only`, `cap_drop: ALL`, `no-new-privileges`, `pids_limit 100`, `mem_limit 128m`, `max_connections 20`, `max_packet_size 4096`, `sys_interval 0`.
- 3 réseaux : `lab-devices` et `lab-apps` internes, `lab-edge` pour le port publié.
- Tests ACL : P1–P7, S1–S7 ; lecture R1–R7 ; isolation I1–I6 + contrôle C1.
Sources : `docs/phase4-countermeasures.md`, `docs/phase4-network-isolation.md`, `secure/docker-compose.yml`, `secure/mosquitto/config/mosquitto.conf`, `secure/mosquitto/config/acl.conf`, `secure/pki/*.ps1`, `secure/pki/*-ext.cnf`, `secure/provision.ps1`, `evidence/phase4-secure-build/acl-baseline-no-acl.txt`, `acl-with-acl.txt`, `acl-hardened.txt`, `acl-read-hardened.txt`, `acl-after-isolation.txt`, `isolation-tests.txt`.

### Phase 5 — validation de la architecture sécurisée
- Positif : certificats valides acceptés, CN utilisé comme identité ; 2 runs × 30 cycles × 2 topics = 60 OK, 0 non confirmé par run ; réception 30/30, 100 %, 0 invalide ; séries identiques à la référence (61 lignes CSV par run).
- TLS : TLS 1.2 et 1.3, suites notées A par Nmap ; TLS 1.3 négocié depuis Kali, vérification OK.
- Négatif : N1 sans certificat, N2 CA inconnue, N3 auto-signé, N4 CA pirate, N5 MQTT en clair sur 8883, N6 expiré, N7 certificat serveur réutilisé, N8 identifiants usurpés : tous refusés ou droits niés.
- Nuance : un abonnement interdit est **acquitté** par le broker mais la livraison est filtrée (R2, R3, R4, R6, R7 conformes).
Sources : `docs/phase5-validation.md`, `evidence/phase5-validation-secure/negative-windows.txt`, `why-N6-N7.txt`, `kali/01-server-cert-check.txt`, `kali/02-tls-params.nmap`, `kali/03-negative-kali.txt`, `broker-secure.log`, `subscriber-run1.log`, `subscriber-run2.log`, `publisher-run1.log`, `publisher-run2.log`, `run1.csv`, `run2.csv`.

### Phases 6 et 7 — NON faites
`evidence/phase6-audit-secure/` ne contient qu'un `.gitkeep` ; `results/` est vide ; aucun commit Phase 6/7.
Elles ne doivent apparaître que comme « prochaines étapes », sans résultat.

## Incidents et leçons visibles dans le dépôt

1. **Scans Nmap interrompus** : `INTERRUPTED-02-lab-ports.nmap` (`-sV -sC` sur 3 ports, 15 min sans sortie) et `INTERRUPTED-03-top1000.nmap`. Remplacés par des scans étagés avec `--max-retries 1`. Leçon : découper et borner les scans.
2. **Horloge Kali décalée** : jusqu'à ~1 h avant synchronisation NTP (contexte à 11:06 EST) ; horodatages antérieurs peu fiables.
3. **Avertissements de permissions** : `passwd` et `acl.conf` world-readable, propriétaire non mosquitto (Phase 2) ; corrigé en Phase 4 (0600, uid/gid 1883).
4. **Extensions du certificat serveur** : commit dédié `d05c35f` « fix server certificate extensions (SAN, serverAuth) » — un certificat sans SAN/EKU adapté casse la vérification.
5. **Nuance d'abonnement ACL** : un SUBSCRIBE interdit reçoit un SUBACK (GRANTED) mais aucun message n'est livré ; la mise en œuvre se fait à la livraison.
6. **Dashboard run 1 avorté** : variable non définie, une connexion supplémentaire dans le journal ; sans impact sur les résultats.
7. **Connexions Docker Desktop** : ouverture TCP à chaque démarrage du broker puis « unexpected eof » avant le handshake TLS ; ce n'est pas une attaque.
8. **Attribution des logs** : les rafales de tests Kali à la même seconde ne peuvent pas être rattachées une à une ; la preuve est l'absence de connexion acceptée.

## Points non vérifiés / exclus des diapositives

- Les deux captures PNG n'ont pas pu être inspectées visuellement par l'outil (modèle sans vision) ; leur contenu est attesté par `evidence/phase3-audit-vulnerable/mqtt-summary.txt` (frame 87 : `admin`/`admin`).
- « retained messages count: 51 » non interprété, non revendiqué (`docs/phase3-audit-results.md`).
- W8 « pas de segmentation » était « expected » en Phase 2 et « not yet assessed » en Phase 3 ; la segmentation n'est prouvée qu'en Phase 4.
- Aucun résultat Phase 6/7 ; aucun audit final de la architecture sécurisée.
- Pas de matériel ESP32 ni Raspberry Pi réel ; pas de VLAN 802.1Q ; pas de révocation de certificats ; conteneurs de test en root.
- Aucun fichier `.key`, `.srl`, `passwd`, `.venv/` ni `.git/` interne n'a été lu.

## Chiffres utilisés dans la présentation (avec source)

| Chiffre / fait | Source |
|---|---|
| 2 ports ouverts / 65 535, 65 533 filtrés, 65,8 s | `evidence/phase3-audit-vulnerable/kali/06-all-ports.nmap` |
| 3 hôtes découverts | `evidence/phase3-audit-vulnerable/kali/01-discovery.nmap` |
| 8883 filtré avant durcissement | `evidence/phase3-audit-vulnerable/kali/02a-port-states.nmap` |
| admin/admin en clair, frame 87 | `evidence/phase3-audit-vulnerable/mqtt-summary.txt` |
| T1/T2/T4/T5 reçus, T3 refusé, T6 lisible | `evidence/phase3-audit-vulnerable/kali/08-access-tests.txt` |
| Télémétrie forgée seq=999 acceptée | `evidence/phase3-audit-vulnerable/spoof-test.csv` |
| W1–W10 | `docs/phase3-audit-results.md` |
| 30/30, 100 %, 0 invalide (référence et sécurisé) | `docs/phase1-validation.md`, `docs/phase5-validation.md`, `subscriber-run*.log` |
| 60 OK / 0 non confirmé par run | `docs/phase5-validation.md`, `publisher-run*.log` |
| 4 publications interdites refusées (P3, P4, P6, P7) | `evidence/phase4-secure-build/acl-hardened.txt` |
| R1–R7 conformes, 0 message `$SYS` | `evidence/phase4-secure-build/acl-read-hardened.txt` |
| I1–I6 + C1 conformes | `evidence/phase4-secure-build/isolation-tests.txt` |
| N1–N8 refusés / niés | `evidence/phase5-validation-secure/negative-windows.txt`, `kali/03-negative-kali.txt` |
| TLS 1.3, AES-256-GCM, vérification OK | `evidence/phase5-validation-secure/kali/01-server-cert-check.txt` |
| Suites TLS notées A | `evidence/phase5-validation-secure/kali/02-tls-params.nmap` |
| 26 commits Phase 0 → 5 | `git log --oneline` |

## Verdict d'audit

Le dépôt raconte une histoire complète et cohérente de la Phase 0 à la Phase 5 : construction, validation, attaque, durcissement, re-validation. Les faits attendus sont présents et sourcés. Les Phases 6 et 7 sont absentes et doivent rester annoncées comme telles.
