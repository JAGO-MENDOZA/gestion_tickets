"""
Local development settings.
"""
from .base import *  # noqa

# DEBUG
# ------------------------------------------------------------------------------
DEBUG = True

# SECRET_KEY
# ------------------------------------------------------------------------------
SECRET_KEY = env(
    "DJANGO_SECRET_KEY",
    default="django-insecure-local-development-key-change-in-production",
)

# CORS
# ------------------------------------------------------------------------------
CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True

# django-debug-toolbar
# ------------------------------------------------------------------------------
if DEBUG:
    try:
        import debug_toolbar  # noqa
        INSTALLED_APPS += ["debug_toolbar"]  # noqa F405
        MIDDLEWARE += ["debug_toolbar.middleware.DebugToolbarMiddleware"]  # noqa F405
        INTERNAL_IPS = ["127.0.0.1", "10.0.2.2"]
    except ImportError:
        # debug_toolbar no está instalado, continuar sin él
        pass

# Cache (use dummy cache for local development if needed)
# ------------------------------------------------------------------------------
# CACHES = {
#     "default": {
#         "BACKEND": "django.core.cache.backends.dummy.DummyCache",
#     }
# }

