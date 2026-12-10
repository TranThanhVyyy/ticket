# TicketDesk Architecture — Django Template + HTMX

## Request flow

`Browser -> Django URL -> LoginRequiredMixin/RoleRequiredMixin -> View/Form -> Service/ORM -> PostgreSQL`

For HTMX:

`Browser -> hx-get/hx-post -> Django View -> partial template -> HTML fragment -> hx-target`

## Data model

- `User` extends `AbstractUser` and has `customer`, `agent`, or `manager` role.
- `Category` contains ticket categories.
- `Ticket` belongs to a creator and optionally an assignee/category.
- `Comment` belongs to a ticket and author.
- `Attachment` belongs to a ticket.
- `TicketExportJob` tracks export status and private file name.
- `SlaNotification` prevents duplicate daily SLA reminders per ticket.

## ERD

```mermaid
erDiagram
    USER ||--o{ TICKET : creates
    USER ||--o{ TICKET : assigned
    CATEGORY ||--o{ TICKET : contains
    TICKET ||--o{ COMMENT : has
    USER ||--o{ COMMENT : writes
    TICKET ||--o{ ATTACHMENT : has
    TICKET ||--o{ TICKET_EXPORT_JOB : requests
    TICKET ||--o{ SLA_NOTIFICATION : notified
```
