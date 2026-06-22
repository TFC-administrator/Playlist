# YouTube Virtual Playlists

A small Flask application for locally managed YouTube virtual playlists. Users authenticate with LDAP, create playlists from pasted YouTube URLs, share playlists with local users, and play them through a dynamically generated YouTube iframe URL.

## Features

- LDAP authentication with Flask-Login sessions.
- One configured local admin account for emergency access when LDAP is unavailable.
- Optional development fallback login via `DEV_LOGIN_ENABLED=true`.
- SQLAlchemy models for users, playlists, playlist items, and shares.
- Owner/edit/view permission checks on playlist routes.
- CSRF protection for all forms with Flask-WTF.
- YouTube URL parsing for watch, youtu.be, shorts, and embed URLs.
- Dynamic iframe URL generation and YouTube fallback launch link.
- SQLite defaults with `DATABASE_URL` configuration so PostgreSQL can be used later.

## Setup

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` for your environment. For local testing without LDAP, set:

```bash
DEV_LOGIN_ENABLED=true
ADMIN_USERNAME=admin
ADMIN_PASSWORD=change-this-admin-password
SECRET_KEY=a-long-random-secret
DATABASE_URL=sqlite:///playlist_dev.db
```

## Initialize the database

```bash
flask --app wsgi.py init-db
```

## Run the app

```bash
flask --app wsgi.py run
```

Open <http://127.0.0.1:5000>. The configured `ADMIN_USERNAME`/`ADMIN_PASSWORD` can log in even when LDAP is unavailable. In development fallback mode, any username can log in and no LDAP password is stored.

## LDAP settings

Configure these variables in `.env` or your deployment environment:

- `LDAP_SERVER_URI`
- `LDAP_BASE_DN`
- `LDAP_USER_SEARCH_FILTER`, for example `(uid={username})`
- `LDAP_BIND_DN` and `LDAP_BIND_PASSWORD` for service-account searches, if needed
- `LDAP_USE_SSL`

LDAP passwords are only used to bind to LDAP during login and are never persisted. The configured local admin password is read from configuration at login time and is not stored in the database.

## Tests

```bash
pytest
```
