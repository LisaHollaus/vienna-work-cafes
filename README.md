# Vienna Work Cafes

A Django and SQLite website for finding coffee shops in Vienna that are suitable for working.

## Phase 1 project structure

```text
coffee_map/
  settings.py
  urls.py
cafes/
  management/commands/import_vienna_cafes.py
  migrations/
  admin.py
  models.py
  tests.py
.env.example
.gitignore
requirements.txt
```

The main data models are `Cafe`, `Rating`, `Comment`, `Source`, and `Report`. OSM import fields are refreshed while the `Cafe.locally_edited_fields` list protects manually edited values. Unnamed OSM cafes are imported too, as long as they have usable coordinates.

## Setup

Python 3.12 or newer is recommended.

### Windows PowerShell

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### macOS/Linux

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

For VS Code, select `.venv` with **Python: Select Interpreter**. Never run project dependencies globally.

## Environment

Copy `.env.example` to `.env`. In production set `DJANGO_DEBUG=False`, a strong `DJANGO_SECRET_KEY`, and the real hostnames in `DJANGO_ALLOWED_HOSTS`.

## OSM import

The import command is networked and should be run from a local machine with outbound access:

```sh
python manage.py import_vienna_cafes
```

Only cafes with an OSM ID and usable coordinates are imported. Existing entries are matched by OSM ID. Fields named in `locally_edited_fields` are not overwritten. Existing data is kept if a request fails or returns no cafes.

## Tests

```sh
python manage.py test
```
