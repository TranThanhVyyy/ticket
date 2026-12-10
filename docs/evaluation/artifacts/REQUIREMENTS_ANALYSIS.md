# Requirements analysis — TicketDesk

Supplemental artifact prepared 10/12/2026. Actors: Customer, Agent, Manager, Celery Worker/Beat. Core GWT stories cover ticket creation, manager assignment, agent resolution, customer closure and manager export. MoSCoW Must scope includes session auth/RBAC, ticket workflow, comments, 5 MiB attachments, search/filter/pagination, dashboard, DRF/JWT, Excel export, Celery/Redis, SLA and Django Template + HTMX. Rules: customers see only own tickets; only managers assign/export; closed tickets reject comment/attachment; SLA reminders are unique per ticket/date.

Source mapping: `apps/accounts/models.py`, `apps/tickets/models.py`, `apps/tickets/views.py`, `apps/tickets/api/`, `apps/tickets/tasks.py`.
