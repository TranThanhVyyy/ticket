# Tuần 08 — Tác vụ nền và tích hợp

- Giáo trình: Celery, Redis, Beat, retry, on_commit, email, export và SLA.
- Nguồn: `apps/tickets/tasks.py`, `config/settings/base.py`, `docker-compose.yml`, `docker-compose.smtp.yml`.
- Minh chứng: export task, SLA duplicate prevention, on_commit email queue và Mailpit API delivery.
- Kết quả tuần 8 được bảo toàn khi bổ sung frontend tuần 9; không tự nâng yêu cầu ngoài minh chứng thực tế.
- Hạn chế: Mailpit là sandbox local; SMTP provider thật chưa được xác minh.
