# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Django 5.1 web application called "Personajes Ilustres" — a management system for famous/illustrious people. Deployed to PythonAnywhere (`roelver.pythonanywhere.com`).

## Development Setup

Uses an Anaconda environment named `DjangoTest` defined in `Mysite/environment.yml`.

```bash
conda activate DjangoTest
python ./Mysite/manage.py runserver 8081
```

**Note:** `conda activate` does not persist in a non-interactive shell (e.g. a background process launched by a tool). In that case use `conda run -n DjangoTest python ./Mysite/manage.py runserver 8081` instead — otherwise the command silently falls back to the `base` env, which lacks `python-decouple` and fails with `ModuleNotFoundError: No module named 'decouple'`.

## Common Commands

All `manage.py` commands run from the repo root with `python ./Mysite/manage.py <command>`:

```bash
python ./Mysite/manage.py runserver 8081      # Start dev server
python ./Mysite/manage.py migrate             # Apply migrations
python ./Mysite/manage.py makemigrations      # Generate migrations
python ./Mysite/manage.py test                # Run all tests
python ./Mysite/manage.py test polls          # Run tests for a specific app
python ./Mysite/manage.py createsuperuser     # Create admin user
```

## Architecture

### Apps

- **home** — Landing page (`/`, `/home/`)
- **polls** — Tutorial-style Q&A polls (`/ilustres/obras/`, shown as "Obras y Trabajos"); models: `Question`, `Choice`, `TodoItem`
- **ilustres** — Main feature: famous people management (`/ilustres/`); model: `IlustresModel` (image source, full name, description)

### URL Structure

| Path | Destination |
|------|-------------|
| `/`, `/home/` | `home` app |
| `/ilustres/obras/` | `polls` app |
| `/ilustres/` | `ilustres` template view |
| `/ilustres/api/ilustres/` | REST API (DRF ViewSet, full CRUD) |
| `/docs/` | Swagger UI API docs (drf-spectacular) |
| `/schema/` | OpenAPI schema (drf-spectacular) |
| `/admin/` | Django admin |

### Key Dependencies

- Django 5.1, Django REST Framework 3.15, Python 3.12
- `django_bootstrap5`, `django_icons` — frontend
- `drf-spectacular` — OpenAPI schema at `/schema/` and Swagger UI at `/docs/`
- SQLite database (`Mysite/db.sqlite3`)

### Settings

Settings live in `Mysite/Mysite/settings.py`. For production (PythonAnywhere), `ALLOWED_HOSTS` must include `roelver.pythonanywhere.com` (currently commented out for local dev). `DEBUG=True` in development.