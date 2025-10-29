"""
Django settings for Remote Desktop Support System
"""
import os
from pathlib import Path
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', 'django-insecure-change-this-in-production')

DEBUG = os.getenv('DEBUG', 'False') == 'True'

ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'accounts',
    'agents',
    'sessions',
    'django_saml2_auth',
    'mozilla_django_oidc',
    'social_django',
    'auth',
    'axes',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'axes.middleware.AxesMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME', 'remote_desktop'),
        'USER': os.getenv('DB_USER', 'postgres'),
        'PASSWORD': os.getenv('DB_PASSWORD', 'postgres'),
        'HOST': os.getenv('DB_HOST', 'localhost'),
        'PORT': os.getenv('DB_PORT', '5432'),
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalization
LANGUAGE_CODE = 'es-es'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 50,
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
        'rest_framework.throttling.ScopedRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',  # Anonymous users
        'user': '1000/hour',  # Authenticated users
        'login': '5/minute',  # Login attempts
        'signalling_token': '30/minute',  # Token generation
        'agent_heartbeat': '120/minute',  # Agent heartbeats
        'session_create': '10/minute',  # Session creation
    }
}

# JWT Settings
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=1),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'ALGORITHM': 'RS256',  # Use RS256 for production
    'SIGNING_KEY': os.getenv('JWT_PRIVATE_KEY', SECRET_KEY),
    'VERIFYING_KEY': os.getenv('JWT_PUBLIC_KEY', None),
    'AUTH_HEADER_TYPES': ('Bearer',),
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
}

# Signalling Token Settings (ephemeral tokens for WebSocket)
SIGNALLING_TOKEN_LIFETIME = timedelta(minutes=int(os.getenv('SIGNALLING_TOKEN_LIFETIME_MINUTES', '10')))
SIGNALLING_JWT_ALGORITHM = os.getenv('SIGNALLING_JWT_ALGORITHM', 'HS256')
SIGNALLING_JWT_SECRET = os.getenv('SIGNALLING_JWT_SECRET', SECRET_KEY)
SIGNALLING_JWT_PRIVATE_KEY = os.getenv('SIGNALLING_JWT_PRIVATE_KEY', None)

# CORS Settings
CORS_ALLOWED_ORIGINS = os.getenv('CORS_ALLOWED_ORIGINS', 'http://localhost:3000,http://localhost:3001').split(',')
CORS_ALLOW_CREDENTIALS = True

# Redis Cache
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': os.getenv('REDIS_URL', 'redis://localhost:6379/1'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}

# Session Configuration
SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
SESSION_CACHE_ALIAS = 'default'

# Security Settings (Production)
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'

# ============================================
# Django-Axes Configuration (Brute-force Protection)
# ============================================
AXES_ENABLED = True
AXES_FAILURE_LIMIT = 5  # Lock after 5 failed attempts
AXES_COOLOFF_TIME = timedelta(minutes=30)  # Lock duration
AXES_LOCK_OUT_BY_COMBINATION_USER_AND_IP = True
AXES_RESET_ON_SUCCESS = True
AXES_LOCKOUT_TEMPLATE = None  # Use default
AXES_LOCKOUT_URL = None  # Use default
AXES_VERBOSE = True
AXES_LOGGER = 'axes.watch_login'

# Use cache for axes
AXES_CACHE = 'default'

# IP resolution (for proxies)
AXES_PROXY_COUNT = int(os.getenv('AXES_PROXY_COUNT', '0'))
AXES_META_PRECEDENCE_ORDER = [
    'HTTP_X_FORWARDED_FOR',
    'HTTP_X_REAL_IP',
    'REMOTE_ADDR',
]

# Only lock out on POST requests
AXES_ONLY_ALLOW_WHITELIST = False
AXES_NEVER_LOCKOUT_WHITELIST = os.getenv('AXES_WHITELIST_IPS', '').split(',') if os.getenv('AXES_WHITELIST_IPS') else []
AXES_NEVER_LOCKOUT_GET = True

# ============================================
# Django-Ratelimit Configuration
# ============================================
RATELIMIT_ENABLE = True
RATELIMIT_USE_CACHE = 'default'
RATELIMIT_VIEW = 'accounts.views.ratelimit_error'  # Custom error view

# Rate limit by IP by default
RATELIMIT_KEY = 'ip'

# ============================================
# SAML Configuration
# ============================================
SAML2_AUTH = {
    'METADATA_AUTO_CONF_URL': os.getenv('SAML_METADATA_URL', ''),
    'ENTITY_ID': os.getenv('SAML_ENTITY_ID', 'https://yourdomain.com/saml/metadata/'),
    'DEFAULT_NEXT_URL': '/',
    'CREATE_USER': True,
    'NEW_USER_PROFILE': {
        'USER_GROUPS': [],
        'ACTIVE_STATUS': True,
        'STAFF_STATUS': False,
        'SUPERUSER_STATUS': False,
    },
    'ATTRIBUTES_MAP': {
        'email': 'email',
        'username': 'username',
        'first_name': 'firstName',
        'last_name': 'lastName',
        'groups': 'groups',
    },
    'TRIGGER': {
        'CREATE_USER': 'auth.saml.create_user',
        'BEFORE_LOGIN': 'auth.saml.before_login',
    },
    'ASSERTION_URL': os.getenv('SAML_ACS_URL', 'https://yourdomain.com/saml/acs/'),
    'USE_JWT': True,
    'FRONTEND_URL': os.getenv('FRONTEND_URL', 'http://localhost:3000'),
}

# ============================================
# OIDC Configuration
# ============================================
OIDC_RP_CLIENT_ID = os.getenv('OIDC_CLIENT_ID', '')
OIDC_RP_CLIENT_SECRET = os.getenv('OIDC_CLIENT_SECRET', '')
OIDC_OP_AUTHORIZATION_ENDPOINT = os.getenv('OIDC_AUTHORIZATION_ENDPOINT', '')
OIDC_OP_TOKEN_ENDPOINT = os.getenv('OIDC_TOKEN_ENDPOINT', '')
OIDC_OP_USER_ENDPOINT = os.getenv('OIDC_USER_ENDPOINT', '')
OIDC_OP_JWKS_ENDPOINT = os.getenv('OIDC_JWKS_ENDPOINT', '')
OIDC_RP_SIGN_ALGO = 'RS256'
OIDC_RP_SCOPES = 'openid email profile groups'
OIDC_CREATE_USER = True
OIDC_USERNAME_ALGO = 'auth.oidc.generate_username'

# ============================================
# LDAP Configuration
# ============================================
if os.getenv('LDAP_ENABLED', 'False') == 'True':
    import ldap
    from django_auth_ldap.config import LDAPSearch, GroupOfNamesType
    
    AUTH_LDAP_SERVER_URI = os.getenv('LDAP_SERVER_URI', 'ldap://localhost:389')
    AUTH_LDAP_BIND_DN = os.getenv('LDAP_BIND_DN', '')
    AUTH_LDAP_BIND_PASSWORD = os.getenv('LDAP_BIND_PASSWORD', '')
    
    AUTH_LDAP_USER_SEARCH = LDAPSearch(
        os.getenv('LDAP_USER_BASE_DN', 'ou=users,dc=example,dc=com'),
        ldap.SCOPE_SUBTREE,
        '(uid=%(user)s)',
    )
    
    AUTH_LDAP_GROUP_SEARCH = LDAPSearch(
        os.getenv('LDAP_GROUP_BASE_DN', 'ou=groups,dc=example,dc=com'),
        ldap.SCOPE_SUBTREE,
        '(objectClass=groupOfNames)',
    )
    
    AUTH_LDAP_GROUP_TYPE = GroupOfNamesType()
    AUTH_LDAP_MIRROR_GROUPS = True
    
    AUTH_LDAP_USER_ATTR_MAP = {
        'first_name': 'givenName',
        'last_name': 'sn',
        'email': 'mail',
    }
    
    AUTH_LDAP_USER_FLAGS_BY_GROUP = {
        'is_active': os.getenv('LDAP_ACTIVE_GROUP', 'cn=active,ou=groups,dc=example,dc=com'),
        'is_staff': os.getenv('LDAP_STAFF_GROUP', 'cn=staff,ou=groups,dc=example,dc=com'),
        'is_superuser': os.getenv('LDAP_ADMIN_GROUP', 'cn=admins,ou=groups,dc=example,dc=com'),
    }
    
    AUTH_LDAP_ALWAYS_UPDATE_USER = True
    AUTH_LDAP_FIND_GROUP_PERMS = True
    AUTH_LDAP_CACHE_TIMEOUT = 3600

# ============================================
# Authentication Backends
# ============================================
AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',  # Default Django auth
]

# Add SAML backend if enabled
if SAML2_AUTH.get('METADATA_AUTO_CONF_URL'):
    AUTHENTICATION_BACKENDS.insert(0, 'auth.backends.SAMLBackend')

# Add OIDC backend if enabled
if OIDC_RP_CLIENT_ID:
    AUTHENTICATION_BACKENDS.insert(0, 'auth.backends.OIDCBackend')

# Add LDAP backend if enabled
if os.getenv('LDAP_ENABLED', 'False') == 'True':
    AUTHENTICATION_BACKENDS.insert(0, 'auth.backends.LDAPBackend')

# ============================================
# SSO Role Mappings
# ============================================
SSO_ROLE_MAPPINGS = {
    'saml': {
        'IT-Support-L1': ['viewer'],
        'IT-Support-L2': ['support'],
        'IT-Admins': ['admin', 'support', 'viewer'],
        'IT-Managers': ['admin', 'support', 'viewer'],
    },
    'oidc': {
        'support-tier1': ['viewer'],
        'support-tier2': ['support'],
        'administrators': ['admin', 'support', 'viewer'],
    },
    'ldap': {
        'cn=support-l1,ou=groups,dc=example,dc=com': ['viewer'],
        'cn=support-l2,ou=groups,dc=example,dc=com': ['support'],
        'cn=admins,ou=groups,dc=example,dc=com': ['admin', 'support', 'viewer'],
    }
}

# ============================================
# Social Auth Configuration (OAuth providers)
# ============================================
SOCIAL_AUTH_PIPELINE = (
    'social_core.pipeline.social_auth.social_details',
    'social_core.pipeline.social_auth.social_uid',
    'social_core.pipeline.social_auth.auth_allowed',
    'social_core.pipeline.social_auth.social_user',
    'social_core.pipeline.user.get_username',
    'social_core.pipeline.user.create_user',
    'social_core.pipeline.social_auth.associate_user',
    'social_core.pipeline.social_auth.load_extra_data',
    'social_core.pipeline.user.user_details',
    'auth.pipeline.map_roles',  # Custom role mapping
)

# ============================================
# TURN/STUN Configuration
# ============================================
TURN_STATIC_SECRET = os.getenv('TURN_STATIC_SECRET', '')
TURN_CREDENTIAL_TTL = int(os.getenv('TURN_CREDENTIAL_TTL', '3600'))  # 1 hour default

TURN_SERVERS = [
    {
        'host': os.getenv('COTURN1_HOST', 'turn1.example.com'),
        'port': int(os.getenv('COTURN1_PORT', '3478')),
        'tls_port': int(os.getenv('COTURN1_TLS_PORT', '5349')),
    },
    {
        'host': os.getenv('COTURN2_HOST', 'turn2.example.com'),
        'port': int(os.getenv('COTURN2_PORT', '3478')),
        'tls_port': int(os.getenv('COTURN2_TLS_PORT', '5349')),
    },
    {
        'host': os.getenv('COTURN3_HOST', 'turn3.example.com'),
        'port': int(os.getenv('COTURN3_PORT', '3478')),
        'tls_port': int(os.getenv('COTURN3_TLS_PORT', '5349')),
    },
]

# ============================================
# Jaeger Tracing Configuration
# ============================================
JAEGER_ENABLED = os.getenv('JAEGER_ENABLED', 'True') == 'True'
JAEGER_AGENT_HOST = os.getenv('JAEGER_AGENT_HOST', 'jaeger')
JAEGER_AGENT_PORT = int(os.getenv('JAEGER_AGENT_PORT', '6831'))
JAEGER_SERVICE_NAME = os.getenv('JAEGER_SERVICE_NAME', 'backend-api')
JAEGER_SAMPLER_TYPE = os.getenv('JAEGER_SAMPLER_TYPE', 'const')
JAEGER_SAMPLER_PARAM = float(os.getenv('JAEGER_SAMPLER_PARAM', '1'))
