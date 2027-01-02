"""Local development settings: SQLite, no cloud services.

Usage:  DJANGO_SETTINGS_MODULE=website.settings_dev python manage.py runserver
"""

import os

from .settings import *  # noqa: F401,F403

DEBUG = True
SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-insecure-key")
ALLOWED_HOSTS = ["*"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.path.join(BASE_DIR, "data", "dev.sqlite3"),
    }
}

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
        "OPTIONS": {"location": os.path.join(BASE_DIR, "data", "files")},
    },
    "submissions": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
        "OPTIONS": {"location": os.path.join(BASE_DIR, "data", "submissions")},
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
ALIVE_CHECKS = []
