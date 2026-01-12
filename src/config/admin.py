from django.contrib.admin import AdminSite
from unfold.sites import UnfoldAdminSite


class SuperAdminSite(AdminSite):
    """Default Django admin for all models at /superadmin/."""

    site_header = "Blitzninja Super Admin"
    site_title = "Super Admin"
    index_title = "All Models"


class CustomAdminSite(UnfoldAdminSite):
    """Custom Unfold admin for User and Post only at /admin/."""

    site_header = "Blitzninja Admin"
    site_title = "Admin"
    index_title = "Dashboard"


superadmin_site = SuperAdminSite(name="superadmin")
custom_admin_site = CustomAdminSite(name="admin")
