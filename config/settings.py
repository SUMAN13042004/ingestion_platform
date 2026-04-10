import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-change-this"
DEBUG = True

ALLOWED_HOSTS = ["*"]


# =========================
# 🔷 APPLICATIONS
# =========================

SHARED_APPS = [
    "django_tenants",
    "tenants",

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

TENANT_APPS = [
    "rest_framework",
    "ingestion",
]

INSTALLED_APPS = list(dict.fromkeys(SHARED_APPS + TENANT_APPS))


# =========================
# 🔷 TENANT CONFIG
# =========================

TENANT_MODEL = "tenants.Client"
TENANT_DOMAIN_MODEL = "tenants.Domain"

DATABASE_ROUTERS = (
    "django_tenants.routers.TenantSyncRouter",
)


# =========================
# 🔷 DATABASE (OPTIMIZED)
# =========================

DATABASES = {
    "default": {
        "ENGINE": "django_tenants.postgresql_backend",
        "NAME": "ingestion_db",
        "USER": "postgres",
        "PASSWORD": "groot",
        "HOST": "localhost",
        "PORT": "5432",
        "CONN_MAX_AGE": 60,  # 🔥 connection reuse
        "OPTIONS": {
            "options": "-c statement_timeout=0"  # no timeout for large ingestion
        },
    }
}


# =========================
# 🔷 MIDDLEWARE
# =========================

MIDDLEWARE = [
    "django_tenants.middleware.main.TenantMainMiddleware",

    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
]


ROOT_URLCONF = "config.urls"


# =========================
# 🔷 TEMPLATES
# =========================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


WSGI_APPLICATION = "config.wsgi.application"


# =========================
# 🔷 INTERNATIONALIZATION
# =========================

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True


# =========================
# 🔷 STATIC
# =========================

STATIC_URL = "static/"


# =========================
# 🔷 DRF
# =========================

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "ingestion.auth.APIKeyAuthentication",
    ]
}


# =========================
# 🔷 CELERY
# =========================

CELERY_BROKER_URL = "redis://127.0.0.1:6379/0"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_BACKEND = "redis://127.0.0.1:6379/0"


# =========================
# 🔷 DEFAULT PK
# =========================

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"