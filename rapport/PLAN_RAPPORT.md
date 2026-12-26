# PLAN_RAPPORT — plan section par section

Toutes les sources renvoient à `AUDIT_RAPPORT.md`. Couleurs : rouge = vulnérable, vert = sécurisé, ambre = prudence, bleu marine = titres.

| § | Section | Affirmations clés | Sources | Figures / tableaux |
|---|---|---|---|---|
| 0 | Page de garde, résumé exécutif, TDM, listes | 5 résultats mesurés : ports exposés 2 → 1 ; 15 PUBLISH lisibles → 0 MQTT décodé ; T1/T2/T4/T5/T6 acceptés → N1–N8 et P3/P4/P6/P7 refusés ; 100,0 % de réception conservé (2 × 30 cycles) ; télémétrie forgée acceptée (spoof-test.csv) puis absente (forged-test.csv, DEMO-03d) | 06-all-ports.nmap ×2, tshark, 08-access-tests, 03-negative-kali, negative-windows, acl-hardened, subscriber-run*.log | Champ TDM, listes des figures et tableaux (champs) |
| 1 | Introduction | MQTT, analogie du bureau de poste (une seule fois), broker = cible, objectifs, périmètre | docs | — |
| 2 | Cadre et règles d'engagement | Laboratoire seulement, comptes de test, données fictives, host-only, rien de destructif ; fiche formalisée le 2026-12-06, après les tests | docker-compose, context.txt | Tableau fiche de périmètre |
| 3 | Méthodologie | 6 étapes, validation avant attaque, outils et versions | docs phase1/3/5 | Tableau outils |
| 4 | Architecture du laboratoire | Topologie, correspondance réel ↔ labo, limites | compose, docs, captures démo | Figure topologie (matplotlib), tableau correspondance |
| 5 | Référence | 2 × 30 cycles, 100,0 %, 0 invalide ; capture loopback 20 PUBLISH | phase1 | Figure DEMO-01-P01, tableau validation |
| 6 | Vulnérable | Config, W1–W10, validation runA/runB 100 % | phase2 | Tableau faiblesses, extrait config |
| 7 | Audit phase 3 | AT-01, AT-06 (interception), AT-04 ; AT-02 partiel, AT-03 N/A, AT-05 non réalisé | phase3 kali, pcap | Figures AT-06-P01, AT-06-P02, DEMO-02a/b/c/e ; tableaux par scénario (attendu / observé séparés) |
| 8 | Contre-mesures | PKI, TLS seul, mTLS, ACL, durcissement, réseaux, VLAN | secure/*, phase4 | Figure chaîne de certificats, tableau ACL coloré, tableau durcissement, tableau VLAN |
| 9 | Validation et ré-audit | Phase 5 positive et négative, phase 6 ; nuance de l'abonnement interdit | phase5, phase6 | Tableaux N1–N8, R1–R7, figures DEMO-03a–03e, RA-06-P01 |
| 10 | Avant / après | Tableau + 3 graphiques mesurés | idem | 3 figures matplotlib |
| 11 | Risques | VUL-01..VUL-10, échelle, appréciation de l'auteur | phase3/4 | Tableau des constats |
| 12 | Preuves d'authenticité | Chronologie git, erreurs visibles, XML Nmap/MAC, SHA-256, tshark, multi-machines, démos, index DEMO-xx, « Comment vérifier » | AUDIT §2–5 | Tableaux |
| 13 | Difficultés et leçons | Incidents prouvés uniquement | AUDIT §4 | Tableau |
| 14 | Limites et perspectives | Liste explicite | docs phase4/5 | — |
| 15 | Conclusion | Risques réduits, pas éliminés | — | — |
| 16 | Annexes | Index des preuves, commandes, extraits de configuration, glossaire, bibliographie | — | Tableaux |

Note sur la numérotation : la consigne liste 17 parties, la page de garde et les éléments liminaires formant la partie 1. Dans le document, les chapitres sont numérotés de 1 (Introduction) à 15 (Conclusion), puis viennent les annexes.

Identifiants de preuve : AT-xx (phase 3), RA-xx (ré-audit phase 6), N/P/R/I/C (tests du dépôt), DEMO-xx-Pnn (re-démonstration du 2026-12-06).
« AT-06 » (interception) est un identifiant attribué dans ce rapport : la consigne ne numérote pas ce scénario.

## Révision finale (2026-12-06, à la demande de l'auteur)
- Cible ramenée à environ 20 pages (résultat : 17 pages A4).
- Section « Preuves d'authenticité » **supprimée** (chronologie git, SHA-256, MAC, statistiques tshark et liste des 11 clips). Ces éléments restent documentés dans `AUDIT_RAPPORT.md`.
- Chapitres renumérotés : 12 Difficultés et leçons, 13 Limites et travaux futurs, 14 Conclusion, puis Annexes (index des preuves, glossaire, bibliographie).
- Figures retenues (12) : topologie, DEMO-01, DEMO-02a, AT-06-P01, DEMO-02e, PKI, RA-06-P01, DEMO-03a, DEMO-03c, DEMO-03d, graphique des ports, graphique des captures.
- Listes des figures et des tableaux générées en texte statique (le champ Word `TOC \c` bloquait la mise à jour automatique).
