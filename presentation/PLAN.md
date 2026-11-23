# PLAN — IoT_Security_Lab.pptx

Format 16:9 (13,333 × 7,5 po). 26 diapositives principales + 3 annexes = 29.
Durée cible : 15 min. Police Segoe UI ; code Consolas. Couleurs : navy #0B1F3A, clair #F5F7FA,
teal #12B5B0, rouge #E5484D (vulnérable), vert #2FB67C (sécurisé), ambre #F5A524 (prudence).
Chaque diapositive de phase porte une frise P0→P7, phase courante en teal, P6/P7 en ambre « à venir ».

| # | Titre-sentence (takeaway) | Visuel | Sources | Analogie |
|---|---|---|---|---|
| 1 | IoT Security Lab : construire, attaquer, puis sécuriser un broker MQTT | Fond navy, titre, auteur | `README.md` | — |
| 2 | Le fil rouge : valider, attaquer, corriger, prouver | Chevrons 5 étapes | `docs/*.md` | — |
| 3 | Un objet connecté qui parle en clair est une conversation publique | Bureau de poste + cartes | `docs/phase3-audit-results.md` | broker = bureau de poste à boîtes aux lettres par thème |
| 4 | Trois architectures, une même méthode : valider avant d'attaquer | Workflow 3 architectures | `README.md`, `docs/phase1-validation.md`, `docs/phase5-validation.md` | — |
| 5 | Le laboratoire tient dans un PC : Docker, une VM Kali, zéro matériel réel | Topologie | `docs/phase1-validation.md`, `docs/phase3-audit-results.md` | — |
| 6 | 26 commits, six phases : une histoire traçable | Frise de commits | `git log --oneline` | — |
| 7 | La référence prouve que le scénario fonctionne : 30/30, 100 % | Diagramme publish/subscribe + stat | `reference/*`, `docs/phase1-validation.md`, `evidence/phase1-reference/*` | boîtes aux lettres par thème |
| 8 | La version vulnérable ajoute le WebSocket, l'anonymat et admin/admin | Comparatif référence / vulnérable | `vulnerable/*`, `docs/phase2-weakness-inventory.md` | porte d'entrée sans serrure |
| 9 | Dix faiblesses nommées W1 à W10, pas une intuition | Tableau groupé coloré | `docs/phase2-weakness-inventory.md`, `docs/phase3-audit-results.md` | — |
| 10 | En 30 secondes, l'attaquant voit deux ports, un mot de passe et une télémétrie | Panneau de chiffres rouges | `evidence/phase3-audit-vulnerable/kali/06-all-ports.nmap`, `mqtt-summary.txt`, `spoof-test.csv` | — |
| 11 | Wireshark affiche admin/admin en clair, sans effort | Capture + annotations | `evidence/phase3-audit-vulnerable/wireshark-connect-credentials-clear.png`, `mqtt-summary.txt` | TLS = enveloppe scellée |
| 12 | Une télémétrie forgée est acceptée comme vraie | Capture flux TCP + CSV | `evidence/phase3-audit-vulnerable/wireshark-follow-tcp-stream-clear.png`, `spoof-test.csv` | — |
| 13 | La matrice d'accès confirme : tout le monde peut tout lire et écrire | Tableau T1–T6 | `evidence/phase3-audit-vulnerable/kali/08-access-tests.txt` | ACL = liste d'invités par étage |
| 14 | TLS scelle le canal, le TLS mutuel vérifie le badge des deux côtés | Diagramme handshake + chaîne | `docs/phase4-countermeasures.md`, `secure/mosquitto/config/mosquitto.conf`, `secure/pki/*` | enveloppe scellée + badge vérifié |
| 15 | Les ACL transforment un hall ouvert en étages réservés | Matrice ACL colorée | `secure/mosquitto/config/acl.conf`, `evidence/phase4-secure-build/acl-hardened.txt` | liste d'invités par étage |
| 16 | Trois réseaux séparés empêchent un objet compromis de tout atteindre | Diagramme 3 segments | `secure/docker-compose.yml`, `docs/phase4-network-isolation.md`, `isolation-tests.txt` | bâtiments séparés |
| 17 | Le conteneur durci retire tout ce qui n'est pas nécessaire | Bouclier + jetons de restrictions | `secure/docker-compose.yml`, `secure/provision.ps1`, `docs/phase4-countermeasures.md` | — |
| 18 | La version sécurisée réussit le test légitime : 60/60, 100 % | Graphique 30/30 ×2 | `docs/phase5-validation.md`, `evidence/phase5-validation-secure/run*.csv`, `subscriber-run*.log` | — |
| 19 | Huit tentatives non autorisées, huit refus | Graphique acceptés / refusés | `evidence/phase5-validation-secure/negative-windows.txt`, `kali/03-negative-kali.txt` | badge vérifié |
| 20 | Nuance : un abonnement interdit est acquitté, mais rien n'est livré | Séquence SUBSCRIBE / SUBACK / filtre | `docs/phase5-validation.md`, `evidence/phase4-secure-build/acl-read-hardened.txt` | liste d'invités appliquée à la porte |
| 21 | Avant/après : de 2 ports ouverts à 1, et huit refus côté sécurisé | Graphique ports + comparatif | `kali/06-all-ports.nmap`, `kali/02-tls-params.nmap`, `negative-windows.txt` | — |
| 22 | Quatre difficultés réelles ont rendu les preuves plus solides | Cartes d'incidents | `docs/phase3-audit-results.md`, `docs/phase5-validation.md`, `INTERRUPTED-*`, `broker.log` | — |
| 23 | Les limites sont explicites : simulation, pas infrastructure industrielle | Cartes de limites | `docs/phase1-validation.md`, `docs/phase4-network-isolation.md`, `docs/phase4-countermeasures.md` | — |
| 24 | Les phases 6 et 7 restent à faire : audit final et comparaison | Frise P6/P7 « à venir » | `evidence/phase6-audit-secure/.gitkeep`, `results/` | — |
| 25 | Récapitulatif : une méthode reproductible, des preuves, des limites | Grille récap 6 cases | ensemble des docs | — |
| 26 | Merci — place aux questions | Fond navy | — | — |
| A1 | Annexe : arborescence du dépôt | Arbre de dossiers | `README.md`, `git ls-files` | — |
| A2 | Annexe : commandes clés, toutes hors ligne | Bloc code Consolas | `audit/*.sh`, `audit/*.ps1` | — |
| A3 | Annexe : glossaire MQTT et sécurité | Tableau 8 termes | `docs/*.md` | — |

## Notes orateur

Chaque diapositive de contenu (2 à 25, A1–A3) reçoit une note parlée de 80 à 150 mots,
en français, finissant par `Source : <chemin(s)>`. Les diapositives 1 et 26 (titre et clôture)
n'ont pas de note obligatoire.

## Règles de mise en page

- Marges 0,55 po ; titre en haut ; zone visuelle à partir de 1,55 po.
- Titres 30–36 pt ; corps ≥ 18 pt ; code Consolas ≥ 14 pt ; 40 mots de corps maximum.
- Rouge = vulnérable, vert = sécurisé, ambre = prudence, teal = neutre.
- Aucune donnée Phase 6/7 présentée comme obtenue.
- Aucun secret, aucune adresse e-mail, aucun identifiant personnel hors auteur de la page de titre.
