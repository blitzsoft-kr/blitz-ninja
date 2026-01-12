from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from unfold.admin import ModelAdmin

from config.admin import custom_admin_site, superadmin_site
from user.models import User


@admin.register(User, site=custom_admin_site)
class UserAdmin(ModelAdmin, BaseUserAdmin):
    """User admin for custom Unfold admin at /admin/."""

    list_display = ["email", "nickname", "is_active", "is_staff", "created_at"]
    list_filter = ["is_active", "is_staff", "is_superuser"]
    search_fields = ["email", "nickname"]
    ordering = ["-created_at"]

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Profile", {"fields": ("nickname",)}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Dates", {"fields": ("last_login",)}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "password1", "password2", "nickname"),
            },
        ),
    )


# Register to superadmin (default Django admin)
superadmin_site.register(User)
