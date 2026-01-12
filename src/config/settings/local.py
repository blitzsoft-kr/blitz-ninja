"""
Local development settings.

Usage:
    DJANGO_ENV=local (default)
"""

from config.settings.base import *  # noqa: F401, F403

DEBUG = True

ALLOWED_HOSTS = ["*"]

# Use console email backend for development
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Disable password validation in development
AUTH_PASSWORD_VALIDATORS = []

# Static files - Django runserver serves directly when DEBUG=True
STATICFILES_DIRS = [BASE_DIR / "static"] if (BASE_DIR / "static").exists() else []  # noqa: F405

# CORS for local frontend development (if needed)
# CORS_ALLOW_ALL_ORIGINS = True

# Debug toolbar (optional - add 'debug_toolbar' to INSTALLED_APPS if needed)
# INTERNAL_IPS = ["127.0.0.1"]

# Celery - run tasks synchronously in development (optional)
# CELERY_TASK_ALWAYS_EAGER = True
