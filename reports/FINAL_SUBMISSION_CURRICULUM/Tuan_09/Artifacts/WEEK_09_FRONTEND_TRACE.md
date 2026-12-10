# Artifact — Week 09 frontend trace

## Source map

- Shared layout and CSRF: `templates/base.html`
- Ticket list/filter: `templates/tickets/ticket_list.html`
- HTMX partial and pagination: `templates/tickets/partials/ticket_table.html`
- Detail/comment/attachment/actions: `templates/tickets/ticket_detail.html`
- Create/update: `templates/tickets/ticket_form.html`
- Dashboard: `templates/tickets/dashboard.html`
- Responsive styling: `apps/tickets/static/tickets/css/ticketdesk.css`
- HTMX behavior: `apps/tickets/static/tickets/css/htmx.css`, `templates/base.html`
- Server-side partial selection/filtering: `apps/tickets/views.py::TicketListView`

## Acceptance checks

1. Full-page list extends `base.html` and includes the table partial.
2. HTMX request (`HX-Request: true`) selects only `ticket_table.html`.
3. Search, status and priority values are passed to the server and reflected in the URL.
4. CSRF token is attached to HTMX requests.
5. CSS includes semantic layout, Flexbox/Grid and responsive breakpoints at 900px and 640px.
