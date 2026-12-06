# AutoLoc

AutoLoc est une application Django de location de véhicules. Les visiteurs peuvent parcourir la flotte, créer un compte client et réserver un véhicule. Un espace privé permet à l'administrateur de gérer les véhicules, réservations, clients et statistiques.

## Visiter le projet

Si une version du site est déjà déployée, ouvrez son URL publique dans votre navigateur. Les adresses `127.0.0.1` et `localhost` décrites ci-dessous ne fonctionnent que sur votre propre ordinateur après avoir lancé le serveur local.

## Lancer le projet en local

### Prérequis

- Python 3.12 ou plus récent
- Git
- `pip` (fourni avec Python dans la plupart des installations)

### 1. Récupérer le dépôt

```bash
git clone https://github.com/XI4M4L1/AutoLoc.git
cd AutoLoc
```

### 2. Créer et activer un environnement Python

Linux ou macOS :

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell :

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Installer les dépendances

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Préparer la base de données

```bash
python manage.py migrate
python manage.py seed_vehicules
```

La commande `seed_vehicules` ajoute les véhicules de démonstration. **Elle supprime d'abord les véhicules déjà présents** ; comme les réservations dépendent des véhicules, n'exécutez pas cette commande sur une base contenant des données à conserver.

### 5. Démarrer le serveur

```bash
python manage.py runserver
```

Visitez ensuite **http://127.0.0.1:8000/**.

Pour arrêter le serveur, utilisez `Ctrl+C` dans le terminal.

## Parcours disponibles

| Parcours | Adresse locale | Accès |
| --- | --- | --- |
| Accueil | [http://127.0.0.1:8000/](http://127.0.0.1:8000/) | Public |
| Catalogue des véhicules | [http://127.0.0.1:8000/catalogue/](http://127.0.0.1:8000/catalogue/) | Public |
| Créer un compte client | [http://127.0.0.1:8000/inscription/](http://127.0.0.1:8000/inscription/) | Public, clients uniquement |
| Connexion client | [http://127.0.0.1:8000/connexion/](http://127.0.0.1:8000/connexion/) | Compte client |
| Profil et réservations | [http://127.0.0.1:8000/profil/](http://127.0.0.1:8000/profil/) | Connexion requise |
| Contact | [http://127.0.0.1:8000/contact/](http://127.0.0.1:8000/contact/) | Public |
| Connexion administrateur | [http://127.0.0.1:8000/connexion/admin/](http://127.0.0.1:8000/connexion/admin/) | Administrateur autorisé |
| Tableau de bord et statistiques | [http://127.0.0.1:8000/dashboard/](http://127.0.0.1:8000/dashboard/) | Administrateur autorisé |
| Administration Django | [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/) | Superutilisateur |

L'inscription publique crée uniquement des comptes clients. Elle ne permet pas de devenir administrateur. Les routes du tableau de bord vérifient les permissions côté serveur ; les utilisateurs non autorisés ne peuvent pas accéder aux statistiques ni aux actions de gestion.

## Créer un compte administrateur local

La base de données fraîchement créée ne contient pas automatiquement de compte administrateur. Pour consulter le dashboard en local, créez un superutilisateur Django :

```bash
python manage.py createsuperuser --username admin@example.com --email admin@example.com
```

Saisissez le mot de passe demandé dans le terminal. Utilisez la même adresse comme nom d'utilisateur et email : le formulaire de connexion admin authentifie avec l'adresse email. Connectez-vous ensuite sur `/connexion/admin/`. Ne partagez pas ce compte ou son mot de passe et choisissez un mot de passe unique.

## API du catalogue

La liste des véhicules est également disponible au format JSON :

```text
/catalogue/api/vehicules/
```

## Tests et vérifications

Depuis la racine du dépôt, avec l'environnement virtuel activé :

```bash
python manage.py check
python manage.py test
```

## Technologies et organisation

- Python et Django
- SQLite pour le développement local
- Templates Django, HTML, CSS, SCSS et JavaScript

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

## Déploiement

La configuration fournie est destinée au développement local, pas à une mise en production telle quelle. Avant de déployer, configurez une clé secrète via une variable d'environnement, désactivez `DEBUG`, définissez `ALLOWED_HOSTS`, utilisez HTTPS et préparez une base de données ainsi que le service des fichiers statiques adaptés à l'hébergeur.
