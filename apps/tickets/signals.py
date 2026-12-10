from django.core.cache import cache
from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .dashboard import DASHBOARD_CACHE_KEY
from .models import Ticket


@receiver([post_save, post_delete], sender=Ticket)
def invalidate_dashboard_cache(**kwargs) -> None:
    transaction.on_commit(lambda: cache.delete(DASHBOARD_CACHE_KEY))
