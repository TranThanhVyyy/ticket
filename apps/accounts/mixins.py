from django.contrib.auth.mixins import AccessMixin
from django.core.exceptions import PermissionDenied
from apps.accounts.models import User

class RoleRequiredMixin(AccessMixin):
    """Yêu cầu người dùng đăng nhập và thuộc danh sách role được phép."""
    allowed_roles: list[str] = []

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if self.allowed_roles and request.user.role not in self.allowed_roles:
            raise PermissionDenied("Bạn không có quyền truy cập trang này.")
        return super().dispatch(request, *args, **kwargs)