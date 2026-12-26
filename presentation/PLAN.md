# Plan des slides — IoT Security Lab

Format : 16:9, 22–26 slides principales + annexes, durée 15 min.
Palette : navy #0B1F3A, light #F5F7FA, teal #12B5B0, red #E5484D (vulnérable), green #2FB67C (sécurisé), amber #F5A524 (attention).

## Slides principales

| # | Titre (phrase-clé) | Type de visuel | Fichiers sources | Analogie |
|---|---------------------|---------------|-----------------|----------|
| 1 | Page de titre : Audit et sécurisation d'une infrastructure IoT MQTT | Logo shapes (lock+chip) | — | — |
| 2 | Un objet connecté qui parle en clair est une carte postale que tout le monde peut lire | Shapes : carte postale ouverte vs enveloppe scellée | — | Carte postale = MQTT sans TLS |
| 3 | Agenda : du problème à la preuve, en 7 actes | Flowchart shapes (arc narratif) | — | — |
| 4 | MQTT en 60 secondes : un bureau de poste pour objets connectés | Shapes : broker = bureau de poste, topics = boîtes aux lettres | — | Broker = bureau de poste |
| 5 | Notre laboratoire simule un réseau IoT complet sur un seul PC | Shapes : topologie lab (Windows, Docker, Kali, VirtualBox) | docs/diagrams/architecture-*.md | — |
| 6 | Phase 1 — La référence fonctionne : 100% de réception, 0 erreur | Chart : barres réception 100% × 2 runs | evidence/phase1-reference/subscriber-run1.log, docs/phase1-validation.md | — |
| 7 | Phase 2 — Nous cassons tout exprès : 10 faiblesses introduites | Shapes : config vulnérable annotée | vulnerable/mosquitto/config/mosquitto.conf, docs/phase2-weakness-inventory.md | Porte ouverte sans serrure |
| 8 | Ce qu'un attaquant voit en 30 secondes : 2 ports, 10 faiblesses | Shapes : écran Nmap stylisé + liste W1-W10 | evidence/phase3-audit-vulnerable/kali/06-all-ports.nmap, docs/phase3-audit-results.md | — |
| 9 | Phase 3 — Wireshark capture les identifiants admin/admin en clair | Screenshot : wireshark-connect-credentials-clear.png avec annotations | evidence/phase3-audit-vulnerable/wireshark-connect-credentials-clear.png | Lire une carte postale |
| 10 | Les données IoT circulent en texte clair sur le réseau | Screenshot : wireshark-follow-tcp-stream-clear.png avec annotations | evidence/phase3-audit-vulnerable/wireshark-follow-tcp-stream-clear.png | — |
| 11 | Un faux capteur injecte des données : le broker accepte sans vérifier | Shapes : workflow spoof + extrait spoof-test.csv | evidence/phase3-audit-vulnerable/spoof-test.csv | Envoyer une lettre avec un faux nom d'expéditeur |
| 12 | Phase 4 — Contre-mesure 1 : TLS chiffre tout le trafic | Shapes : TLS handshake simplifié | secure/mosquitto/config/mosquitto.conf, docs/phase4-countermeasures.md | Enveloppe scellée |
| 13 | Contre-mesure 2 : le TLS mutuel vérifie l'identité dans les deux sens | Shapes : mutual TLS + chaîne de certificats CA → serveur → client | secure/pki/gen-ca-server.ps1, secure/pki/gen-clients.ps1 | Badge vérifié dans les deux sens |
| 14 | Contre-mesure 3 : les ACL limitent chaque identité à ses propres topics | Table colorée : matrice ACL (esp32-01, dashboard, admin) | secure/mosquitto/config/acl.conf, evidence/phase4-secure-build/acl-hardened.txt | Liste d'invités par étage |
| 15 | Contre-mesure 4 : trois réseaux isolés empêchent le mouvement latéral | Shapes : 3 segments réseau (devices, apps, edge) | docs/phase4-network-isolation.md, evidence/phase4-secure-build/isolation-tests.txt | Bâtiments séparés avec un seul couloir |
| 16 | Contre-mesure 5 : le conteneur est durci jusqu'à l'os | Shapes : layers de durcissement empilés | secure/docker-compose.yml | Coffre-fort avec 6 serrures |
| 17 | Phase 5 — La validation prouve que la sécurité ne casse pas le service | Chart : réception 100% sur 2 runs (référence vs sécurisé, côte à côte) | evidence/phase5-validation-secure/subscriber-run1.log, docs/phase5-validation.md | — |
| 18 | Tous les tests négatifs sont refusés : chaque porte est verrouillée | Table colorée : N1-N8 tous REFUSED/DENIED | evidence/phase5-validation-secure/negative-windows.txt, evidence/phase5-validation-secure/kali/03-negative-kali.txt | — |
| 19 | Avant / Après : de 10 faiblesses à 0 faiblesse non traitée | Shapes : tableau comparatif W1-W10, rouge → vert | docs/phase4-countermeasures.md | — |
| 20 | Ports exposés : de 2 ouverts à 1 seul, chiffré | Chart : barres avant (2 ports) vs après (1 port TLS) | evidence/phase3-audit-vulnerable/kali/06-all-ports.nmap, evidence/phase5-validation-secure/kali/02-tls-params.nmap | — |
| 21 | Difficultés et leçons : chaque erreur nous a appris quelque chose | Shapes : timeline incidents (scans interrompus, horloge, fix certificat, nuance ACL) | evidence/phase3-audit-vulnerable/kali/INTERRUPTED-*, docs/phase5-validation.md | — |
| 22 | Limites de la simulation : ce que Docker ne peut pas remplacer | Shapes : icônes avec croix (pas de vrai ESP32, pas de VLAN, pas de révocation, root) | docs/phase4-countermeasures.md, docs/phase4-network-isolation.md | — |
| 23 | Prochaines étapes : Phase 6 et Phase 7 restent à faire | Shapes : progress strip avec Phases 6-7 en gris | — | — |
| 24 | Récapitulatif : une page pour tout retenir | Shapes : synthèse visuelle (architecture, chiffres clés, résultat) | — | — |
| 25 | Conclusion : un laboratoire qui prouve que la sécurité IoT se construit couche par couche | Shapes : stack de couches de sécurité | — | Oignon de sécurité |

## Slides annexes (après la conclusion)

| A# | Titre | Contenu |
|----|-------|---------|
| A1 | Arborescence du dépôt | Arbre textuel des fichiers clés |
| A2 | Commandes clés du lab | Code Consolas : docker compose, publisher, subscriber, Nmap |
| A3 | Glossaire | MQTT, broker, TLS, mTLS, ACL, CA, PKI, Nmap, Wireshark |
| A4 | Chronologie des commits | Timeline git log |

## Notes de conception
- Phase strip (barre de progression P0-P7) sur chaque slide de phase, phase courante en teal, phases 6-7 en gris
- Chaque slide de contenu a des notes de présentateur (80-150 mots en français) avec Source : chemin
- Les screenshots sont copiées dans presentation/assets/ et redimensionnées
- Couleur rouge = vulnérable, vert = sécurisé, amber = attention, sur CHAQUE slide de façon cohérente
