# TicketDesk handover status

## Current state (2026-12-10)

- Current branch: `main` (fast-forwarded from `refactor/django-template-htmx`).
- The working tree contains the inherited Django Template + HTMX refactor, SLA migration/task, benchmark script, architecture and RTM documents. No reset, clean, or history rewrite was performed.
- The old React/Vite frontend is removed from the working tree as part of the inherited refactor; the Django API remains available.

## Verified during handover

- `manage.py check`: passed.
- `manage.py showmigrations --plan`: all listed migrations, including `tickets.0004_slanotification`, applied in the local database.
- Initial `manage.py test` result: 0 tests discovered (Django's default test discovery does not match the repository's `tests.py` layout).
- Initial pytest result: collection failed because `apps` was not a Python package. Added `apps/__init__.py` to restore the intended `apps.tickets` import path.
- Ruff initially found one unused `statistics` import in `tools/benchmark_postgresql.py`; removed it.
- Final pytest result: 19 tests passed; coverage is 84% total for `apps`.
- Final Ruff result: all checks passed.
- Docker Compose configuration is valid; web, PostgreSQL, Redis, Celery worker and Beat are running locally.
- Final MUST follow-up: added requirements/design artifacts, a Ticket composite index with an N+1 regression test, and an optional Mailpit SMTP sandbox. The suite now has 20 passing tests.

## Inherited changes

The handover began with 41 tracked paths changed (including the frontend removal) plus untracked Django templates, SLA migration, static CSS, architecture/RTM documents and benchmark tooling. Existing reports and evidence under `reports/FINAL_SUBMISSION_CURRICULUM` were preserved.

## Final acceptance follow-up

1. Keep SMTP/public deployment limitations explicitly marked for student/mentor confirmation.
2. Reconcile any report wording that still says 85% coverage with the current 84% total-app run.

## Blockers / limitations

- SMTP delivery is not verified without a real provider or sandbox account.
- Public deployment, VPS/Nginx/HTTPS/Sentry and GitHub Actions run status require external access and are not assumed to be complete.
- The official curriculum source is represented by the workspace copy referenced by the RTM; external document access was not required for this local handover pass.
