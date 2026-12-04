"""Configurações do projeto Django.

Toda configuração sensível vem de variável de ambiente (veja `.env.example` e o README).
O padrão é sempre o seguro: sem `DJANGO_DEBUG=true`, o projeto roda em modo de produção e
exige `DJANGO_SECRET_KEY`.
"""

from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from django.utils.csp import CSP

from config.env import carregar_arquivo_env, env_bool, env_int, env_lista, env_str

BASE_DIR = Path(__file__).resolve().parent.parent

# `.env` só para desenvolvimento; variáveis já definidas no ambiente têm prioridade.
carregar_arquivo_env(Path(env_str("DJANGO_ENV_FILE", str(BASE_DIR / ".env"))))

DEBUG = env_bool("DJANGO_DEBUG", padrao=False)

SECRET_KEY = env_str("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    if not DEBUG:
        msg = (
            "Defina DJANGO_SECRET_KEY. Em produção ela é obrigatória; no desenvolvimento, "
            "copie .env.example para .env (ele define DJANGO_DEBUG=true)."
        )
        raise ImproperlyConfigured(msg)
    SECRET_KEY = "django-insecure-somente-para-desenvolvimento"  # noqa: S105  # nosec B105

ALLOWED_HOSTS = env_lista("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")
CSRF_TRUSTED_ORIGINS = env_lista("DJANGO_CSRF_TRUSTED_ORIGINS")

# Nome exibido no <title>, no cabeçalho e no rodapé de todas as páginas.
NOME_SISTEMA = env_str("DJANGO_NOME_SISTEMA", "Meu Projeto Django")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Necessário para o FORM_RENDERER abaixo achar os templates padrão de formulário.
    "django.forms",
    # Apps locais (em apps/)
    "apps.core",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.csp.ContentSecurityPolicyMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                # Disponibiliza {{ csp_nonce }} para <script nonce="..."> quando necessário.
                "django.template.context_processors.csp",
                # {{ nome_sistema }} em todos os templates.
                "apps.core.context_processors.sistema",
            ],
        },
    },
]

# Formulários renderizados pelos templates do projeto (templates/django/forms/), que
# complementam o Django com anúncio de erros (role="alert") e obrigatórios em texto.
FORM_RENDERER = "django.forms.renderers.TemplatesSetting"

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Araguaina"
USE_I18N = True
USE_TZ = True
LOCALE_PATHS = [BASE_DIR / "locale"]

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------------------------------------------------------------- Content Security Policy
# Ativa também no desenvolvimento, para que uma violação apareça antes de chegar à produção.
# Nada de 'unsafe-inline': estilos ficam em arquivos .css (o html-validate já proíbe o atributo
# style) e scripts em arquivos .js. Se um <script> inline for inevitável, use
# <script nonce="{{ csp_nonce }}">.
SECURE_CSP = {
    "default-src": [CSP.SELF],
    "script-src": [CSP.SELF, CSP.NONCE],
    "style-src": [CSP.SELF],
    "img-src": [CSP.SELF, "data:"],
    "font-src": [CSP.SELF],
    "connect-src": [CSP.SELF],
    "object-src": [CSP.NONE],
    "base-uri": [CSP.SELF],
    "form-action": [CSP.SELF],
    "frame-ancestors": [CSP.NONE],
}

# ---------------------------------------------------------------- Logging
# Tudo vai para o console (stdout/stderr), que o servidor de aplicação ou o orquestrador
# coleta. Erros de requisição (HTTP 500) são sempre registrados.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "padrao": {"format": "{asctime} {levelname} {name}: {message}", "style": "{"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "padrao"},
    },
    "root": {"handlers": ["console"], "level": env_str("DJANGO_LOG_LEVEL", "INFO")},
    "loggers": {
        "django.request": {"handlers": ["console"], "level": "ERROR", "propagate": False},
    },
}

# ---------------------------------------------------------------- Segurança em produção
# Ativada só com DEBUG=False, para não exigir HTTPS no desenvolvimento local.
# Validada no CI com: python manage.py check --deploy --fail-level WARNING
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    # HSTS: comece com um valor baixo e aumente (ex.: 31536000 = 1 ano) depois de confirmar
    # que todo o site, inclusive subdomínios, funciona só em HTTPS. É difícil de desfazer.
    SECURE_HSTS_SECONDS = env_int("DJANGO_HSTS_SECONDS", 3600)
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    # HSTS preload inscreve o domínio na lista embutida dos navegadores (quase irreversível).
    # É decisão de quem administra o domínio, não do código; por isso o aviso fica silenciado.
    SILENCED_SYSTEM_CHECKS = ["security.W021"]
    # Atrás de proxy reverso/balanceador que termina o TLS, defina DJANGO_BEHIND_PROXY=true.
    if env_bool("DJANGO_BEHIND_PROXY"):
        SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
