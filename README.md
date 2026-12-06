# AutoLoc

**AutoLoc** est une application web de location de véhicules développée entièrement avec **Django**. Elle permet de découvrir un catalogue de véhicules, de créer un compte client et de réserver un véhicule. Un espace d'administration privé permet de gérer les véhicules, les réservations, les clients et les statistiques.

## Aperçu du site

![Capture d'écran complète du site AutoLoc](docs/screenshots/autoloc-preview.webp)

> AutoLoc est présenté ici comme un projet de portfolio. Il n'est pas déployé en ligne : la capture ci-dessus montre le rendu de la version exécutée localement.

## Fonctionnalités

- Présentation et catalogue de véhicules
- Inscription et authentification des clients
- Réservation de véhicules
- Profil client et suivi des réservations
- Formulaire de contact
- Dashboard administrateur privé
- Gestion des véhicules, réservations et clients
- Statistiques de gestion
- API JSON du catalogue

## Technologies

- **Python**
- **Django** — framework web principal, logique serveur et templates
- HTML, CSS / SCSS
- JavaScript
- SQLite pour le développement local

Le projet est construit autour de Django : les vues, les routes, l'authentification, les fonctionnalités métier et le rendu des pages sont gérés par l'application Django.

## Installation et lancement en local

Tu peux cloner le dépôt et lancer AutoLoc sur ton ordinateur pour explorer le site.

### Prérequis

- Python **3.12 ou plus récent**
- Git
- pip

### 1. Cloner le dépôt

```bash
git clone https://github.com/XI4M4L1/AutoLoc.git
cd AutoLoc
```

### 2. Créer et activer un environnement virtuel

**Linux / macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Installer les dépendances

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configurer l'environnement local

Django lit les paramètres depuis les variables d'environnement (il ne charge pas automatiquement les fichiers `.env`). Le fichier `.env.example` répertorie les variables attendues. Génère une clé locale aléatoire et configure le mode de développement avant d'exécuter les commandes Django.

**Linux / macOS**

```bash
export DJANGO_SECRET_KEY="$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')"
export DJANGO_DEBUG=True
export DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
```

**Windows PowerShell**

```powershell
$env:DJANGO_SECRET_KEY = py -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
$env:DJANGO_DEBUG = "True"
$env:DJANGO_ALLOWED_HOSTS = "localhost,127.0.0.1"
```

`DJANGO_SECRET_KEY` est obligatoire. Ne partage jamais sa valeur et n'ajoute pas de fichier `.env` rempli à Git. La valeur de `DJANGO_DEBUG` est `False` par défaut. Les paramètres HTTPS/cookies sécurisés s'activent par défaut hors mode DEBUG ; ne les désactive pas sur un site public. Configure `DJANGO_CSRF_TRUSTED_ORIGINS` seulement avec les origines HTTPS exactes que tu contrôles.

### 5. Préparer la base de données et les véhicules de démonstration

```bash
python manage.py migrate
python manage.py seed_vehicules
```

La commande `seed_vehicules` ajoute des véhicules de démonstration, mais **supprime d'abord les véhicules existants**. Ne l'exécute pas sur une base contenant des données que tu souhaites conserver ; cette commande est facultative.

### 6. Démarrer le serveur Django

```bash
python manage.py runserver
```

Ouvre ensuite cette adresse dans ton navigateur :

**http://127.0.0.1:8000/**

Pour arrêter le serveur, appuie sur `Ctrl+C` dans le terminal.

## Pages à explorer

Toutes les URL ci-dessous sont locales et fonctionnent après le démarrage du serveur.

| Page | URL locale | Accès |
| --- | --- | --- |
| Accueil | [http://127.0.0.1:8000/](http://127.0.0.1:8000/) | Public |
| Catalogue | [http://127.0.0.1:8000/catalogue/](http://127.0.0.1:8000/catalogue/) | Public |
| Inscription client | [http://127.0.0.1:8000/inscription/](http://127.0.0.1:8000/inscription/) | Client |
| Connexion client | [http://127.0.0.1:8000/connexion/](http://127.0.0.1:8000/connexion/) | Client |
| Profil et réservations | [http://127.0.0.1:8000/profil/](http://127.0.0.1:8000/profil/) | Connexion requise |
| Contact | [http://127.0.0.1:8000/contact/](http://127.0.0.1:8000/contact/) | Public |
| Connexion admin | [http://127.0.0.1:8000/connexion/admin/](http://127.0.0.1:8000/connexion/admin/) | Administrateur autorisé |
| Dashboard | [http://127.0.0.1:8000/dashboard/](http://127.0.0.1:8000/dashboard/) | Administrateur autorisé |
| Administration Django | [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/) | Superutilisateur |

L'inscription publique crée uniquement des comptes clients. Elle ne donne pas de privilèges administrateur. Les accès au dashboard et aux actions de gestion sont vérifiés côté serveur.

## Créer un administrateur local (facultatif)

Pour tester l'espace administrateur sur ta propre installation, crée un superutilisateur Django :

```bash
python manage.py createsuperuser --username admin@example.com --email admin@example.com
```

Saisis le mot de passe demandé dans le terminal. Pour le formulaire de connexion administrateur, utilise l'adresse email comme identifiant, puis connecte-toi sur :

**http://127.0.0.1:8000/connexion/admin/**

Ce compte est uniquement destiné à ton environnement local. Ne partage pas tes identifiants.

Le compte doit être créé manuellement avec `createsuperuser` ; le projet ne crée aucun compte ni mot de passe administrateur par défaut.

## API du catalogue

L'endpoint du catalogue de véhicules au format JSON est disponible localement :

```text
http://127.0.0.1:8000/catalogue/api/vehicules/
```

## Vérifications

Depuis la racine du projet, avec l'environnement virtuel activé :

```bash
python manage.py check
python manage.py test
```

## Sécurité et limites
- **Clé compromise :** une ancienne `SECRET_KEY` a été commitée dans le dépôt public. Considère-la comme compromise et ne la réutilise jamais. La configuration actuelle exige une nouvelle valeur `DJANGO_SECRET_KEY`, générée localement comme indiqué ci-dessus. La suppression d'une clé dans un commit ultérieur ne l'efface pas de l'historique Git ; cet historique n'a pas été réécrit. Si cette clé a servi à une instance accessible, remplace-la immédiatement dans cet environnement et invalide les sessions et jetons signés encore valides.
- L'administration Django et le dashboard AutoLoc sont limités aux comptes actifs avec `is_staff=True` et `is_superuser=True`. Les actions qui modifient des données utilisent POST et la protection CSRF Django.
- Les limiteurs de tentatives de connexion et de contact utilisent le cache Django. La configuration par défaut est en mémoire locale, adaptée au développement mono-processus ; un déploiement multi-worker doit configurer un cache partagé pour éviter les contournements entre processus.
- SQLite et les contrôles d'intervalles de réservation ne constituent pas une garantie contre les courses concurrentes sous forte charge. Une mise en production nécessiterait une base adaptée, des contraintes/verrous transactionnels appropriés, ainsi que des tests de concurrence.
- HSTS n'est pas activé par défaut : configure-le seulement après avoir vérifié que le domaine et tous les sous-domaines concernés restent accessibles en HTTPS. `python manage.py check --deploy` signale actuellement cette configuration manquante.
- Ce dépôt ne configure pas à lui seul un serveur de production, un proxy TLS, une politique de sauvegarde, une supervision, ni une protection anti-bot avancée. Avant tout déploiement, configure ces composants, les domaines autorisés, HTTPS et les cookies, puis exécute `python manage.py check --deploy`.
- N'utilise pas `seed_vehicules` sur une base contenant des données à conserver : cette commande efface les véhicules existants avant de charger ses données de démonstration.

## Structure du projet

```text
apps/
├── accounts/    # Inscription client, connexion, profil et contact
├── catalogue/   # Véhicules, réservations et API du catalogue
└── dashboard/   # Gestion privée et statistiques
config/          # Configuration et routes Django
static/          # CSS, JavaScript, images et sources SCSS
manage.py
requirements.txt
```

## Statut

Projet de portfolio, conçu et exécuté localement. Aucune démo publique en direct n'est actuellement disponible.

## Auteur

**XIAMALI**

- GitHub : [@XI4M4L1](https://github.com/XI4M4L1)
