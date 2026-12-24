from pathlib import Path
import os
from datetime import timedelta

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-r&&l1@z#bhdy9ld6ei1z)jxn#f6d80!9)i8z_osb1a!-ubc^_b'
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"

DEBUG = True

ALLOWED_HOSTS = ['*']

AUTH_USER_MODEL = 'accounts.User'

INSTALLED_APPS = [
    'daphne',
    'channels',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django_jalali',
    'django_filters',
    'captcha',
    'axes',
    'accounts.apps.AcountsConfig',
    'tracking.apps.TrackingConfig',
    'ticket.apps.TicketConfig',
    'vehicles.apps.VehiclesConfig',
]
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.auth.middleware.LoginRequiredMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'axes.middleware.AxesMiddleware',
]

ROOT_URLCONF = 'Transfer.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates']
        ,
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'Transfer.wsgi.application'
ASGI_APPLICATION = 'Transfer.asgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator', },
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', },
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator', },
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator', },
]

AUTHENTICATION_BACKENDS = [
    'axes.backends.AxesStandaloneBackend',
    'django.contrib.auth.backends.ModelBackend',
]

AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = timedelta(minutes=15)
AXES_USERNAME_FORM_FIELD = 'username'
AXES_LOCKOUT_PARAMETERS = [['username', 'ip_address']]
AXES_RESET_ON_SUCCESS = True
AXES_LOCKOUT_TEMPLATE = 'accounts/lockout.html'

CAPTCHA_CHALLENGE_FUNCT = 'captcha.helpers.math_challenge'

SESSION_COOKIE_AGE = 60 * 60 * 2  # بعد از ۲ ساعت بی‌فعالیتی، نشست منقضی می‌شود
SESSION_SAVE_EVERY_REQUEST = True  # هر درخواست، مهلت را تمدید می‌کند (انقضای لغزان)
SESSION_COOKIE_HTTPONLY = True  # پیش‌فرض است؛ جاوااسکریپت نمی‌تواند کوکی را بخواند

LANGUAGE_CODE = 'fa'  # پیام‌های خطای رمز عبور فارسی می‌شوند
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'tracking:request'

TIME_ZONE = 'Asia/Tehran'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATICFILES_DIRS = (BASE_DIR / 'static/',)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media/'

# Email
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = "shadiim77@gmail.com"
EMAIL_HOST_PASSWORD = "cpkl ikfj lnqr auir"
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER
PASSWORD_RESET_TIMEOUT = 60 * 60
