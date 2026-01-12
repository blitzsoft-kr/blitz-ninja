from django import forms

from core.models import MediaAsset


class MediaAssetField(forms.Field):
    """Form field for selecting a single MediaAsset via dropzone widget."""

    def __init__(self, category="general", **kwargs):
        self.category = category
        kwargs.setdefault("widget", MediaDropzoneWidget(category=category))
        kwargs.setdefault("required", False)
        super().__init__(**kwargs)

    def clean(self, value):
        if not value:
            return None
        try:
            asset_id = int(value)
            return MediaAsset.objects.get(id=asset_id)
        except (ValueError, MediaAsset.DoesNotExist) as exc:
            raise forms.ValidationError("Invalid media asset") from exc

    def prepare_value(self, value):
        if value is None:
            return ""
        if isinstance(value, MediaAsset):
            return str(value.id)
        if hasattr(value, "id"):
            return str(value.id)
        return str(value) if value else ""


class MediaDropzoneWidget(forms.Widget):
    """Drag-and-drop widget for uploading a single media asset."""

    template_name = "widgets/admin_media_dropzone.html"

    def __init__(self, category="general", attrs=None):
        self.category = category
        super().__init__(attrs)

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        context["widget"]["category"] = self.category

        # Get image URL for existing asset
        image_url = None
        if value:
            try:
                asset_id = int(value) if not isinstance(value, MediaAsset) else value.id
                asset = MediaAsset.objects.get(id=asset_id) if not isinstance(value, MediaAsset) else value
                image_url = asset.url
            except (ValueError, MediaAsset.DoesNotExist):
                pass
        context["widget"]["image_url"] = image_url
        return context

    class Media:
        css = {"all": ["css/admin-media-dropzone.css"]}
        js = ["js/admin-media-dropzone.js"]
