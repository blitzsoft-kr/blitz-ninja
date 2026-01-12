from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path
from django.views.generic import TemplateView

from config.admin import custom_admin_site, superadmin_site
from config.api import api

urlpatterns = [
    path("admin/", custom_admin_site.urls),  # Unfold (User, Post, Notice)
    path("superadmin/", superadmin_site.urls),  # Default (all models)
    path("api/", api.urls),
    path("tinymce/", include("tinymce.urls")),  # TinyMCE editor
    path("demo/", TemplateView.as_view(template_name="demo.html")),
]

# Serve static files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
