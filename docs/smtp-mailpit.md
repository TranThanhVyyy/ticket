# Local SMTP sandbox verification

The default Compose stack intentionally keeps Django's console email backend. For an end-to-end SMTP test without external credentials, start the optional override:

```powershell
docker compose -f docker-compose.yml -f docker-compose.smtp.yml up -d
```

- SMTP endpoint: `127.0.0.1:1025`
- Mailpit UI: `http://127.0.0.1:8025`
- The override sets the web/worker/beat services to Django's SMTP backend and does not contain credentials.

Trigger a ticket assignment or status change, then verify the message recipient, subject and body in Mailpit. This proves SMTP sandbox delivery, not delivery through a real provider or to an external mailbox.
