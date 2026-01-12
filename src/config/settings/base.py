"""
Base settings shared across all environments.
"""

from datetime import timedelta
from pathlib import Path

from config.secrets import secrets

BASE_DIR = Path(__file__).resolve().parent.parent.parent

SECRET_KEY = secrets("SECRET_KEY")

ALLOWED_HOSTS = secrets.list("ALLOWED_HOSTS", default=[])

# CSRF trusted origins (derived from SERVER_HOST for admin panel)
_server_host = secrets("SERVER_HOST", default="localhost")
CSRF_TRUSTED_ORIGINS = secrets.list("CSRF_TRUSTED_ORIGINS", default=[f"http://{_server_host}:8000"])

# Application definition
INSTALLED_APPS = [
    # Unfold must be before django.contrib.admin
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",
    # Django
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",
    "django.forms",
    # Third party
    "ninja_extra",
    "ninja_jwt",
    "tinymce",
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "allauth.socialaccount.providers.google",
    # Local apps
    "core",
    "user",
    "post",
    "notice",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "allauth.account.middleware.AccountMiddleware",
]

ROOT_URLCONF = "config.urls"

FORM_RENDERER = "django.forms.renderers.TemplatesSetting"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Database
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": secrets("DB_NAME", default="blitzninja"),
        "USER": secrets("DB_USER", default="root"),
        "PASSWORD": secrets("DB_PASSWORD", default=""),
        "HOST": secrets("DB_HOST", default="localhost"),
        "PORT": secrets("DB_PORT", default="3306"),
        "OPTIONS": {
            "charset": "utf8mb4",
            "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

# Custom user model
AUTH_USER_MODEL = "user.User"

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Authentication backends
AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
]

# Internationalization
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# Static files (configured per environment)
STATIC_URL = "static/"

# Default primary key field type
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Sites framework (required by allauth)
SITE_ID = 1

# Allauth configuration
ACCOUNT_USER_MODEL_USERNAME_FIELD = None
ACCOUNT_LOGIN_METHODS = {"email"}
ACCOUNT_SIGNUP_FIELDS = ["email*", "password1*", "password2*"]
ACCOUNT_EMAIL_VERIFICATION = "optional"
ACCOUNT_UNIQUE_EMAIL = True

# Allow connecting multiple social accounts to one user
SOCIALACCOUNT_EMAIL_AUTHENTICATION = True
SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT = True
SOCIALACCOUNT_STORE_TOKENS = True

SOCIALACCOUNT_PROVIDERS = {
    "google": {
        "SCOPE": ["profile", "email"],
        "AUTH_PARAMS": {"access_type": "online"},
        "APP": {
            "client_id": secrets("GOOGLE_CLIENT_ID", default=""),
            "secret": secrets("GOOGLE_CLIENT_SECRET", default=""),
        },
    },
    # Easy to add more providers:
    # "github": {...},
    # "apple": {...},
}

# Ninja JWT configuration
NINJA_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=secrets.int("JWT_ACCESS_LIFETIME_MINUTES", default=60)),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=secrets.int("JWT_REFRESH_LIFETIME_DAYS", default=7)),
}

# Celery configuration
CELERY_BROKER_URL = secrets("CELERY_BROKER_URL", default="redis://localhost:6379/0")
CELERY_RESULT_BACKEND = secrets("CELERY_RESULT_BACKEND", default="redis://localhost:6379/0")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE

# Server host for public URLs (used to derive presigned URLs, etc.)
SERVER_HOST = secrets("SERVER_HOST", default="localhost")

# S3 / MinIO configuration
S3_ENDPOINT_URL = secrets("S3_ENDPOINT_URL", default=None)
S3_PRESIGN_ENDPOINT_URL = secrets("S3_PRESIGN_ENDPOINT_URL", default=f"http://{SERVER_HOST}:9000")
S3_ACCESS_KEY = secrets("S3_ACCESS_KEY", default="")
S3_SECRET_KEY = secrets("S3_SECRET_KEY", default="")
S3_BUCKET_NAME = secrets("S3_BUCKET_NAME", default="blitzninja")
S3_REGION = secrets("S3_REGION", default="ap-northeast-2")
S3_PUBLIC_URL = secrets("S3_PUBLIC_URL", default=f"http://{SERVER_HOST}:9000/{S3_BUCKET_NAME}")

# FCM configuration
FCM_PROJECT_ID = secrets("FCM_PROJECT_ID", default="")
FCM_SERVICE_ACCOUNT_FILE = secrets("FCM_SERVICE_ACCOUNT_FILE", default="")

# Unfold admin configuration
UNFOLD = {
    "SITE_TITLE": "Blitzninja",
    "SITE_HEADER": "Blitzninja Admin",
    "SITE_SYMBOL": "rocket_launch",
}

# TinyMCE configuration
TINYMCE_DEFAULT_CONFIG = {
    "theme": "silver",
    "height": 500,
    "menubar": True,
    "plugins": [
        "advlist", "autolink", "lists", "link", "image", "charmap", "preview",
        "anchor", "searchreplace", "visualblocks", "code", "fullscreen",
        "insertdatetime", "media", "table", "code", "help", "wordcount",
    ],
    "toolbar": (
        "undo redo | blocks | bold italic backcolor | "
        "alignleft aligncenter alignright alignjustify | "
        "bullist numlist outdent indent | image media link | removeformat | help"
    ),
    "images_upload_handler": "presignedUploadHandler",
    "automatic_uploads": True,
    "file_picker_types": "image",
    "images_reuse_filename": False,
}
