import os
from urllib.parse import urlsplit

from dotenv import load_dotenv

load_dotenv()

# Telegram Bot Token (получить у @BotFather)
TG_BOT_TOKEN = os.getenv("TG_BOT_TOKEN", "")

# Admin user IDs (comma-separated Telegram user IDs)
# Example: ADMIN_IDS=123456789,987654321
_admin_ids_str = os.getenv("ADMIN_IDS", "")
ADMIN_IDS = [int(x.strip()) for x in _admin_ids_str.split(",") if x.strip().isdigit()]

# VK Teams API
_CLOUD_ROOT = "https://u.myteam.vmailru.net/api/v139"


def _url(name, default):
    value = (os.getenv(name, "").strip() or default).rstrip("/")
    parts = urlsplit(value)
    if (parts.scheme not in ("http", "https") or not parts.hostname
            or parts.username is not None or parts.query or parts.fragment):
        raise ValueError(f"{name}: укажите URL с http(s):// без логина, параметров и фрагмента")
    return value


# Поддерживаем и прежний полный адрес RAPI, и просто адрес сервера.
_api = _url("VKTEAMS_API_BASE", _CLOUD_ROOT + "/rapi")
_parts = urlsplit(_api)
_origin = f"{_parts.scheme}://{_parts.netloc}"
_root = _api.removesuffix("/rapi") if _parts.path else _api + "/api/v139"
VKTEAMS_API_BASE = _root + "/rapi"
VKTEAMS_AUTH_BASE = _url("VKTEAMS_AUTH_BASE", _root + "/wim/auth")
VKTEAMS_FILES_BASE = _url("VKTEAMS_FILES_BASE", _root + "/files")
VKTEAMS_WEB_ORIGIN = _url(
    "VKTEAMS_WEB_ORIGIN", "https://myteam.mail.ru" if _root == _CLOUD_ROOT else _origin
)
if urlsplit(VKTEAMS_WEB_ORIGIN).path:
    raise ValueError("VKTEAMS_WEB_ORIGIN: укажите адрес без пути")

VKTEAMS_AVATAR_BASES = [VKTEAMS_FILES_BASE]
if VKTEAMS_FILES_BASE == _CLOUD_ROOT + "/files":
    VKTEAMS_AVATAR_BASES.insert(0, "https://ub.myteam.vmailru.net/api/v139/files")

# Настройки экспорта
MESSAGES_PER_REQUEST = 900  # Максимум ~1000, используем 900 для надёжности
DELAY_BETWEEN_REQUESTS = 0.3  # Уменьшено с 0.5 благодаря connection pooling
MAX_FILE_SIZE_MB = 50  # Лимит Telegram для файлов

# URL для раздачи файлов экспорта (без trailing slash)
# Пример: http://89.208.231.122:8080
PUBLIC_URL = os.getenv("PUBLIC_URL", "http://localhost:8080")

# Лимиты файлов экспорта
MAX_DISK_GB = int(os.getenv("MAX_DISK_GB", "20"))      # Всего GB на машине для файлов экспорта
MAX_EXPORT_GB = int(os.getenv("MAX_EXPORT_GB", "2"))   # Лимит одной выгрузки в GB
