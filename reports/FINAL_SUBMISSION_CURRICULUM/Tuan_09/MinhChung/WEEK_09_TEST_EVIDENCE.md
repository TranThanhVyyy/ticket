# Week 09 test evidence

Executed from commit `39f11fd` on branch `feat/week-09` using a Python 3.12 Linux container with dependencies from `requirements.txt`.

```text
Python 3.12.16
ruff 0.17.6
System check identified no issues (0 silenced).
No changes detected
25 passed
TOTAL ... 85% on the current Windows workspace
All checks passed!
```

The focused HTMX assertion is `apps/tickets/tests.py::test_htmx_filter_returns_ticket_table_partial_only`; additional checks cover dashboard fetch, mobile markup, and idempotent seed data.

## Real browser evidence

Screenshots were captured with Playwright against the running Django development server (`localhost:8001`) backed by Docker PostgreSQL and seeded demo data:

- `screenshots/01-ticket-list-desktop.png`
- `screenshots/02-dashboard-desktop.png`
- `screenshots/03-htmx-search-desktop.png`
- `screenshots/04-ticket-list-mobile.png`
- `screenshots/05-mobile-menu-open.png`
