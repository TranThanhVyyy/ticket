# System design — TicketDesk

Supplemental artifact prepared 10/12/2026. Browser requests use Django Template + HTMX; Django/DRF uses PostgreSQL; Redis carries Celery work; Worker handles export/email and Beat schedules cleanup/SLA. The physical ERD is represented by `apps/tickets/models.py` and migrations: User/Category/Ticket/Comment/Attachment/TicketExportJob/SlaNotification. `Ticket` has the `(status, -created_at)` index from migration `0005_ticket_status_created_idx`.

HTML routes are in `apps/accounts/urls.py` and `apps/tickets/urls.py`; API/OpenAPI routes are in `config/urls.py` and `apps/tickets/api_urls.py`. Assignment sequence: authenticated request → database transaction → `on_commit` queue → Redis → Celery worker → SMTP/Mailpit.
