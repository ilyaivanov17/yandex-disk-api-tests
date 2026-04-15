import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    BASE_URL = "https://cloud-api.yandex.net/v1/disk"
    OAUTH_TOKEN = os.getenv("YANDEX_DISK_OAUTH_TOKEN")

    if not OAUTH_TOKEN:
        raise ValueError(
            "Токен не найден. Установите переменную YANDEX_DISK_OAUTH_TOKEN в .env"
        )

    HEADERS = {
        "Authorization": f"OAuth {OAUTH_TOKEN}",
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    REQUEST_TIMEOUT = 30

settings = Settings()