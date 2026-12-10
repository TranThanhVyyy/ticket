# Test results

Date: 10/12/2026.

```text
python -m pytest -q       -> 20 passed
coverage                  -> 84% total apps
ruff check .              -> All checks passed locally with Ruff 0.11
manage.py check           -> no issues
makemigrations --check    -> no changes detected
docker compose config     -> valid
```

SMTP sandbox: Mailpit received one message from `send_ticket_change_email`; this is local sandbox evidence, not a real provider delivery.

PR #1 CI: FAIL at Ruff on commit `76f73aa`. The failure was reproduced locally and fixed with the minimal Ruff configuration change in the follow-up branch. GitHub CI has not rerun for the fix.
