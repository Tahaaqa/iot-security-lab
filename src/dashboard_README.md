# Tableau de bord temps réel (`dashboard.py`)

Abonné MQTT qui sert aussi une page web locale : http://127.0.0.1:8080 (écoute uniquement sur 127.0.0.1).
Dépendances : bibliothèque standard Python + paho-mqtt 2.2.0. Aucun CDN ni ressource externe.

## Lancement (architecture sécurisée, TLS mutuel)

Depuis la racine du dépôt, avec le venv `.venv` activé :

```powershell
python src/dashboard.py --host localhost --port 8883 --cafile secure\certs\ca.crt --certfile secure\certs\clients\dashboard.crt --keyfile secure\certs\clients\dashboard.key --csv evidence\phase6-audit-secure\dashboard-run.csv
```

Ouvrir ensuite http://127.0.0.1:8080 dans un navigateur. Arrêt : `Ctrl+C`.

Sans `--cafile`, la connexion se fait en MQTT clair (par ex. `--port 1883`).

## Options

| Option | Rôle |
|---|---|
| `--host`, `--port` | Broker MQTT (défaut `localhost:1883`) |
| `--cafile` | CA du broker, active TLS |
| `--certfile`, `--keyfile` | Certificat/clé client (TLS mutuel) ; seul le **chemin** est passé |
| `--client-id` | Identifiant MQTT (défaut `dashboard`) |
| `--username`, `--password` | Authentification par mot de passe (optionnelle) |
| `--topic` | Filtre de topic (répétable ; défaut `iot/+/temperature` et `iot/+/humidity`) |
| `--csv PATH` | Ajoute chaque message valide au fichier CSV (`rx_time, topic, device_id, seq, metric, value, msg_timestamp`) |
| `--web-port` | Port HTTP du tableau de bord (défaut 8080) |
| `--no-mqtt` | Auto-test : démarre le serveur web seul, interroge `/` et `/api/state`, puis quitte |

## Ce que montre la page

- **Connexion** : broker, statut (Connecté / Déconnecté / Erreur avec la raison), TLS actif ou non, version TLS et suite chiffrée lues sur le socket réel, identité client (CN lu dans le certificat, sinon le nom du fichier).
- **Graphiques** température et humidité (60 derniers points) avec la dernière valeur en grand.
- **Compteurs** : messages valides et invalides, taux de réception par mesure calculé sur les numéros `seq` (reçus / attendus sur la plage, comme `subscriber.py`), temps depuis le dernier message.
- **Table** des 15 derniers messages avec le payload JSON brut.
- Boutons **Exporter CSV** (tous les messages reçus depuis le démarrage ou la dernière réinitialisation) et **Réinitialiser** (vide l'état en mémoire, pas le fichier `--csv`).

Toutes les valeurs proviennent des messages reçus du broker. Aucune donnée simulée.

## Points d'API

- `GET /` : page HTML
- `GET /api/state` : état JSON
- `GET /api/export.csv` : export CSV
- `POST /api/reset` : réinitialisation de l'état en mémoire
