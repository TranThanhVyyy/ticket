# TicketDesk React frontend

The React app is the primary user interface. Django remains the backend and
continues to provide session authentication, the database, and the `/api/`
endpoints. The previous Django-rendered screens remain available under
`/legacy/`.

## Run locally on Windows

1. Start Django from the project directory:

   ```powershell
   .\.venv312\Scripts\python.exe manage.py runserver 8000
   ```

2. In a second terminal, start the frontend:

   ```powershell
   Set-Location frontend
   npm install
   npm run dev
   ```

3. Open `http://127.0.0.1:5173`. Vite forwards `/api/` requests to Django on
   port 8000; the browser and API share the session cookie through the proxy.

## Build and checks

Run these commands from `frontend\`:

```powershell
npm run build
npm run lint
```

The build is written to `frontend\dist\frontend\`. Django serves the built SPA
for application routes and discovers its assets through static files. API and
legacy routes are kept separate.

Run the backend test class from the project directory:

```powershell
.\.venv312\Scripts\python.exe manage.py test apps.tickets.tests.TicketWorkflowTests --settings=config.settings.test
```

## Week 8 background tasks

Install the backend dependencies after updating the environment:

```powershell
.\.venv312\Scripts\python.exe -m pip install -r requirements.txt
.\.venv312\Scripts\python.exe manage.py migrate
```

Start a Redis server on `127.0.0.1:6379`, then run these in separate terminals
from the project directory:

```powershell
.\.venv312\Scripts\celery.exe -A config worker --pool=solo --loglevel=INFO
.\.venv312\Scripts\celery.exe -A config beat --loglevel=INFO
```

Ticket-change email is queued only after the database transaction commits.
Development uses Django's console email backend; SMTP can be configured with
the variables shown in `.env.example`. The manager dashboard can start an
Excel export, poll its status, and download the result through an authenticated
endpoint. Export files are stored outside the public media directory and are
removed after the configured retention period.

The dashboard cache uses Redis when `CACHE_REDIS_URL` is set and otherwise
uses a per-process in-memory cache for local development.

Measure the dashboard's cold-cache and warm-cache response times from the
project directory after migrations and with a manager account available:

```powershell
.\.venv312\Scripts\python.exe tools\benchmark_dashboard.py
```
