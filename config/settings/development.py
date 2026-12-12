"""Development settings. Imports everything from base and loosens a few knobs."""
from .base import *  # noqa: F401,F403
from .base import env_bool

DEBUG = env_bool("DJANGO_DEBUG", True)

# Permissive hosts for local containers / browsers.
ALLOWED_HOSTS = ["*"]

# Console email backend during development.
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Make logging chatty in dev.
LOGGING["root"]["level"] = "DEBUG"  # noqa: F405
LOGGING["loggers"]["apps"]["level"] = "DEBUG"  # noqa: F405
LOGGING["loggers"]["services"]["level"] = "DEBUG"  # noqa: F405
