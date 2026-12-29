# EquipFlow

Gestion du parc d'équipements, des réservations et de la maintenance (Flask, MySQL, Docker).

## Prérequis
Docker et Docker Compose. Sans Docker : Python 3.13.

## Variables d'environnement
| Nom | Rôle |
|---|---|
| `SECRET_KEY` | Signature des sessions (`python -c "import secrets; print(secrets.token_hex(32))"`) |
| `MYSQL_PASSWORD`, `MYSQL_ROOT_PASSWORD` | Base de données (lettres et chiffres uniquement) |
| `SEED_PASSWORD` | Mot de passe des comptes de démonstration |

## Lancement avec Docker
```bash
cp .env.example .env      # puis remplir les valeurs
docker compose up --build
```
Migrations et données de démonstration sont appliquées au démarrage.

## Lancement sans Docker (SQLite)
```bash
python -m venv venv
source venv/bin/activate            # Windows : venv\Scripts\activate
pip install -r requirements-dev.txt
export SECRET_KEY=... SEED_PASSWORD=...   # PowerShell : $env:SECRET_KEY="..."
flask --app wsgi db upgrade
flask --app wsgi seed
flask --app wsgi run
```

## URLs
| Service | Docker | Sans Docker |
|---|---|---|
| Application | http://localhost:8080 | http://localhost:5000 |
| Swagger | http://localhost:8080/api/docs/ | http://localhost:5000/api/docs/ |
| SonarQube | http://localhost:9000 | |

## Comptes de test
`admin@equipflow.ma`, `technician@equipflow.ma`, `user@equipflow.ma` (mot de passe : `SEED_PASSWORD`).

## Tests
```bash
pytest --cov --cov-report=term --cov-report=xml
```

## SonarQube
- **Local** : `docker compose --profile quality up -d sonarqube`, créer le projet `equipflow` et un jeton, puis lancer le scanner :
  `docker run --rm --network host -e SONAR_HOST_URL=http://localhost:9000 -e SONAR_TOKEN=... -v "$PWD:/usr/src" sonarsource/sonar-scanner-cli`
- **CI (SonarCloud)** : ajouter le secret `SONAR_TOKEN`, la variable `SONAR_HOST_URL=https://sonarcloud.io`, puis `sonar.organization` et la bonne clé dans `sonar-project.properties`. Sans jeton, l'étape est ignorée.

## Architecture
```
app/            modèles, règles métier (services.py), RBAC (security.py)
app/routes/     contrôleurs
app/templates/  interface
tests/          tests unitaires et d'intégration
migrations/     schéma de base de données
docker/         image Nginx
```
