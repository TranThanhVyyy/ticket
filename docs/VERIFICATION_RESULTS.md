# Verification results

Date: 2026-12-10 (Asia/Saigon)

| Check | Result | Notes |
|---|---|---|
| `manage.py check` | PASS | No system-check issues. |
| `manage.py showmigrations --plan` | PASS | Local plan shows all migrations applied, including SLA notification. |
| `manage.py test` | 0 DISCOVERED | Django default discovery found no tests because project uses `tests.py`; not evidence of passing tests. |
| `pytest` before fix | FAIL | Collection imported `tickets.models`; fixed by adding `apps/__init__.py`. |
| `pytest -q` | PASS | 22 tests passed; SQLite test settings. |
| Ruff | PASS | All checks passed. |
| Coverage | PASS | 84% total for `apps` (current run). |
| Docker/Compose | PASS | Config valid; web/db/redis/worker/beat running locally. |
| SMTP | NOT RUN | Requires provider/sandbox credentials. |
| HTTP login page | PASS | `http://127.0.0.1:8000/accounts/login/` returned 200. |
| Swagger UI | PASS | `http://127.0.0.1:8000/api/docs/` returned 200. |
| OpenAPI schema | PASS | `http://127.0.0.1:8000/api/schema/` returned 200. |
| Mailpit SMTP sandbox | PASS | Worker task delivered one message to local Mailpit API; not a real provider. |
