from django.contrib import admin
from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "username",
        "full_name",
        "email",
        "is_admin",
        "storage_path",
        "created_at",
    )
    search_fields = ("username", "full_name", "email")
    list_filter = ("is_admin", "is_active")
