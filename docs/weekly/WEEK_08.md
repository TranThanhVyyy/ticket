# Tuần 08 — Tác vụ nền và tích hợp

- Giáo trình: Celery, Redis, Beat, retry, on_commit, email, export và SLA.
- Nguồn: `apps/tickets/tasks.py`, `config/settings/base.py`, `docker-compose.yml`, `docker-compose.smtp.yml`.
- Test/minh chứng: export task, SLA duplicate prevention, on_commit email queue, Mailpit API delivery.
- Hạn chế: Mailpit là sandbox local; SMTP provider thật chưa được xác minh.
