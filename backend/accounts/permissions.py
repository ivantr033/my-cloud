from typing import cast
from rest_framework.permissions import BasePermission
from .models import User


class IsAdminRole(BasePermission):
    message = "Доступ разрешён только администраторам."

    def has_permission(self, request, view) -> bool:  # type: ignore
        if not request.user or not request.user.is_authenticated:
            return False
        user = cast(User, request.user)
        return bool(user.is_admin)
