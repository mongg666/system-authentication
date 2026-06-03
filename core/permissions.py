from rest_framework.permissions import BasePermission
from .models import UserRole, Permission


class ResourcePermission(BasePermission):
    """
    Проверяет, имеет ли пользователь разрешение с codename = {resource}.{action}
    или является superuser (обход проверки).
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True

        resource = getattr(view, 'resource', None)
        action = getattr(view, 'action', None)
        if not resource or not action:
            return False

        codename = f"{resource}.{action}"
        user_roles = UserRole.objects.filter(
            user=request.user
        ).values_list('role_id', flat=True)
        return Permission.objects.filter(
            codename=codename,
            roles__id__in=user_roles
        ).exists()


class IsAdmin(BasePermission):
    """
    Доступ только для администраторов (роль 'admin' или superuser).
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return (
            request.user.is_superuser or
            UserRole.objects.filter(
                user=request.user, role__name='admin'
            ).exists()
        )