# TicketDesk

TicketDesk is a support-ticket application built with Django and Django REST
Framework, with a React frontend. Django provides session authentication,
role-based access, ticket APIs, and database access.

## Local setup on Windows

1. Create a Python environment and install backend dependencies:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. Create a local environment file and configure it:

   ```powershell
   Copy-Item .env.example .env
   ```

   Set a unique `SECRET_KEY` in `.env` (for example, generate one with
   `python -c "import secrets; print(secrets.token_urlsafe(50))"`). Configure
   `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` for PostgreSQL.
   Never commit `.env` or paste its values into source files.

3. Apply migrations and start Django:

   ```powershell
   .\.venv\Scripts\python.exe manage.py migrate
   .\.venv\Scripts\python.exe manage.py runserver
   ```

4. In a separate terminal, start the React development server:

   ```powershell
   Set-Location frontend
   npm install
   npm run dev
   ```

   Open `http://127.0.0.1:5173`. Vite proxies `/api/` requests to Django on
   port 8000. To serve the built frontend through Django instead, run
   `npm run build` in `frontend/`.

## Checks

Run the backend tests with the isolated SQLite test settings:

```powershell
.\.venv\Scripts\python.exe manage.py test apps.tickets.tests --settings=config.settings.test
```

Run the frontend checks from `frontend/`:

```powershell
npm run build
npm run lint
```

The test settings use an in-memory SQLite database and do not modify the
development PostgreSQL database.

## Background tasks

The Celery worker and Beat scheduler require Redis. Set `REDIS_URL`, start
Redis, then run these commands from the project directory in separate
terminals:

```powershell
.\.venv\Scripts\celery.exe -A config worker --pool=solo --loglevel=INFO
.\.venv\Scripts\celery.exe -A config beat --loglevel=INFO
```

Development email uses the console backend by default. Configure SMTP only
through environment variables when needed. The dashboard uses an in-memory
cache unless `CACHE_REDIS_URL` is configured.

## Weekly evidence

The notes in `docs/weekly-evidence/` map current source code to internship
weeks 4–8. They were recorded on 2026-12-10 as a retrospective backfill and
are not historical weekly snapshots. Local Word reports and demo screenshots
are excluded from Git because they contain student information.

### Technology and curriculum status

- **Backend:** Django 5.2, Django REST Framework 3.16.
- **API authentication:** Session/CSRF remains for the React application; JWT access
  and refresh endpoints are available under `/api/auth/token/`.
- **API documentation:** OpenAPI and Swagger are available at `/api/schema/` and
  `/api/docs/`.
- **Frontend:** React 19/TypeScript/Vite is implemented; the curriculum normally
  prescribes Django templates plus HTMX at weeks 9–11. React is an extension and
  differs from the base frontend track.
- **Database/cache:** PostgreSQL and Redis.
- **Background tasks:** Celery worker and Beat.
- **Packaging:** Docker, Docker Compose and GitHub Actions CI.

## Docker

```powershell
Copy-Item .env.example .env
docker compose up --build
docker compose run --rm web python manage.py migrate
```

The web service is exposed on `http://127.0.0.1:8000`.

## Test and coverage

```powershell
python manage.py test apps.tickets.tests --settings=config.settings.test
coverage run --source=apps manage.py test apps.tickets.tests --settings=config.settings.test
coverage report --show-missing
ruff check .
npm run build
npm run lint
```

## Repository hygiene

`.env`, Python environments, generated frontend assets, uploaded media, and
private exports are excluded by `.gitignore`. Review `git status` before
committing and do not add credentials or private user data.
