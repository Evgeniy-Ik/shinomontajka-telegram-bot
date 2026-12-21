import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _split_csv(value: str) -> set[int]:
    items = set()
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            items.add(int(part))
        except ValueError:
            continue
    return items


@dataclass(frozen=True)
class Settings:
    telegram_bot_token: str
    proxyapi_key: str
    proxyapi_base_url: str
    proxyapi_model: str
    data_dir: Path
    excel_file: Path
    log_file: Path
    log_level: str
    allowed_telegram_ids: set[int]
    max_history_messages: int
    request_timeout: int
    group_reply_all: bool

    @property
    def telegram_api_base(self) -> str:
        return f"https://api.telegram.org/bot{self.telegram_bot_token}"


def get_settings() -> Settings:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    proxy_key = os.getenv("PROXYAPI_KEY", "").strip()
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not set. Add it to .env")
    if not proxy_key:
        raise RuntimeError("PROXYAPI_KEY is not set. Add it to .env")

    data_dir = Path(os.getenv("DATA_DIR", "./data"))
    if not data_dir.is_absolute():
        data_dir = (BASE_DIR / data_dir).resolve()
    data_dir.mkdir(parents=True, exist_ok=True)

    excel_name = os.getenv("EXCEL_FILE", "leads.xlsx").strip() or "leads.xlsx"
    excel_file = data_dir / excel_name

    log_dir = Path(os.getenv("LOG_DIR", "./logs"))
    if not log_dir.is_absolute():
        log_dir = (BASE_DIR / log_dir).resolve()
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / (os.getenv("LOG_FILE", "bot.log").strip() or "bot.log")

    return Settings(
        telegram_bot_token=token,
        proxyapi_key=proxy_key,
        proxyapi_base_url=os.getenv("PROXYAPI_BASE_URL", "https://api.proxyapi.ru/openai/v1").strip().rstrip("/"),
        proxyapi_model=os.getenv("PROXYAPI_MODEL", "gpt-4o-mini").strip(),
        data_dir=data_dir,
        excel_file=excel_file,
        log_file=log_file,
        log_level=os.getenv("LOG_LEVEL", "INFO").strip().upper(),
        allowed_telegram_ids=_split_csv(os.getenv("ALLOWED_TELEGRAM_IDS", "")),
        max_history_messages=max(4, int(os.getenv("MAX_HISTORY_MESSAGES", "20"))),
        request_timeout=max(10, int(os.getenv("REQUEST_TIMEOUT", "60"))),
        group_reply_all=os.getenv("GROUP_REPLY_ALL", "false").strip().lower() in {"1", "true", "yes", "on"},
    )
