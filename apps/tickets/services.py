from functools import partial

from django.db import transaction

from .tasks import send_ticket_change_email


def queue_ticket_change_email(ticket_id, actor_id, change: str) -> None:
    transaction.on_commit(
        partial(
            send_ticket_change_email.delay,
            str(ticket_id),
            str(actor_id) if actor_id else "",
            change,
        )
    )
