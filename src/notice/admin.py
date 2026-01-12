from django import forms
from django.contrib import admin
from tinymce.widgets import TinyMCE
from unfold.admin import ModelAdmin

from config.admin import custom_admin_site, superadmin_site
from core.admin_widgets import MediaAssetField
from notice.models import Notice


class NoticeAdminForm(forms.ModelForm):
    """Custom form with TinyMCE widget for content field."""

    content = forms.CharField(
        widget=TinyMCE(attrs={"cols": 80, "rows": 30}),
    )
    thumbnail = MediaAssetField(category="notice")

    class Meta:
        model = Notice
        fields = "__all__"


@admin.register(Notice, site=custom_admin_site)
class NoticeAdmin(ModelAdmin):
    """Notice admin for custom Unfold admin at /admin/."""

    form = NoticeAdminForm
    list_display = ["title", "author", "is_published", "created_at"]
    list_filter = ["is_published", "created_at"]
    search_fields = ["title", "content"]
    readonly_fields = ["author"]
    ordering = ["-created_at"]

    class Media:
        js = ["js/tinymce-upload.js"]

    def save_model(self, request, obj, form, change):
        if not change:  # Creating new notice
            obj.author = request.user
        super().save_model(request, obj, form, change)


# Register to superadmin (default Django admin)
superadmin_site.register(Notice)
