"""
Production settings.

Usage:
    DJANGO_ENV=prod
"""

from config.settings.base import *  # noqa: F401, F403

DEBUG = False

# Security settings
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

# HTTPS settings (enable when using HTTPS)
# SECURE_SSL_REDIRECT = True
# SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
# SESSION_COOKIE_SECURE = True
# CSRF_COOKIE_SECURE = True
# SECURE_HSTS_SECONDS = 31536000  # 1 year
# SECURE_HSTS_INCLUDE_SUBDOMAINS = True
# SECURE_HSTS_PRELOAD = True

# Email configuration (configure for your email provider)
# EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
# EMAIL_HOST = config("EMAIL_HOST", default="")
# EMAIL_PORT = config("EMAIL_PORT", default=587, cast=int)
# EMAIL_USE_TLS = True
# EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="")
# EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")
# DEFAULT_FROM_EMAIL = config("DEFAULT_FROM_EMAIL", default="noreply@example.com")

# Static files - serve from S3
# Run `python manage.py collectstatic` to upload static files to S3
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "storages.backends.s3boto3.S3StaticStorage",
    },
}

# S3 storage settings for django-storages
AWS_ACCESS_KEY_ID = S3_ACCESS_KEY  # noqa: F405
AWS_SECRET_ACCESS_KEY = S3_SECRET_KEY  # noqa: F405
AWS_STORAGE_BUCKET_NAME = S3_BUCKET_NAME  # noqa: F405
AWS_S3_REGION_NAME = S3_REGION  # noqa: F405
AWS_S3_ENDPOINT_URL = S3_ENDPOINT_URL  # noqa: F405
AWS_S3_CUSTOM_DOMAIN = S3_PUBLIC_URL.replace("https://", "").replace("http://", "") if S3_PUBLIC_URL else None  # noqa: F405
AWS_QUERYSTRING_AUTH = False  # Public static files
AWS_S3_FILE_OVERWRITE = True  # Overwrite files with same name
AWS_DEFAULT_ACL = "public-read"
AWS_LOCATION = "static"  # Static files prefix in bucket

STATIC_URL = f"{S3_PUBLIC_URL}/static/" if S3_PUBLIC_URL else f"https://{AWS_STORAGE_BUCKET_NAME}.s3.{AWS_S3_REGION_NAME}.amazonaws.com/static/"  # noqa: F405

# Logging
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{levelname} {asctime} {module} {process:d} {thread:d} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
    "loggers": {
        "django": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
    },
}

# Cache (Redis)
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": CELERY_BROKER_URL,  # noqa: F405
    }
}

# Session (use cache for better performance)
SESSION_ENGINE = "django.contrib.sessions.backends.cache"
SESSION_CACHE_ALIAS = "default"
