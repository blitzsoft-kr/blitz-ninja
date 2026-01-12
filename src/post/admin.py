from django import forms
from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline

from config.admin import custom_admin_site, superadmin_site
from core.admin_widgets import MediaAssetField
from post.models import Post, PostImage


class PostImageInlineForm(forms.ModelForm):
    media_asset = MediaAssetField(category="post")

    class Meta:
        model = PostImage
        fields = "__all__"


class PostImageInline(TabularInline):
    model = PostImage
    form = PostImageInlineForm
    extra = 0


@admin.register(Post, site=custom_admin_site)
class PostAdmin(ModelAdmin):
    """Post admin for custom Unfold admin at /admin/."""

    list_display = ["title", "author", "is_published", "created_at"]
    list_filter = ["is_published", "created_at"]
    search_fields = ["title", "content"]
    autocomplete_fields = ["author"]
    ordering = ["-created_at"]
    inlines = [PostImageInline]


# Register to superadmin (default Django admin)
superadmin_site.register(Post)
superadmin_site.register(PostImage)
