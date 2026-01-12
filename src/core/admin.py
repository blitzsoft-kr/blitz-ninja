from config.admin import superadmin_site
from core.models import DeviceToken, MediaAsset

# Only register to superadmin (not custom admin)
superadmin_site.register(MediaAsset)
superadmin_site.register(DeviceToken)
