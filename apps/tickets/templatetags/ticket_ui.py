from django import template
from django.utils import timezone

register = template.Library()


@register.filter
def time_ago(value):
    if not value:
        return ""
    seconds = max(0, int((timezone.now() - value).total_seconds()))
    if seconds < 60:
        return "vừa xong"
    if seconds < 3600:
        return f"{seconds // 60} phút trước"
    if seconds < 86400:
        return f"{seconds // 3600} giờ trước"
    return f"{seconds // 86400} ngày trước"


@register.filter
def nav_current(request, url_name):
    return bool(request and getattr(request.resolver_match, "url_name", "") == url_name)
