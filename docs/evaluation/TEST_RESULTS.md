# Test results

Ngày kiểm tra: 10/12/2026.

```text
python -m pytest -q       -> 20 passed
coverage                  -> 84% total apps
ruff check .              -> All checks passed
manage.py check           -> no issues
makemigrations --check    -> no changes detected
docker compose config     -> valid
```

SMTP sandbox: Mailpit nhận 1 message từ `send_ticket_change_email`; đây là local sandbox evidence, không phải xác nhận SMTP provider thật.
