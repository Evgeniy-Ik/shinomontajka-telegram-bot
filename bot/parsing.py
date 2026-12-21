import re


DATA_BLOCK_RE = re.compile(r"\[ДАННЫЕ ДЛЯ ТАБЛИЦЫ\](.*?)(?:\n```|\Z)", re.IGNORECASE | re.DOTALL)

FIELD_MAP = {
    "дата обращения": "timestamp_utc",
    "имя/обращение": "name",
    "имя": "name",
    "обращение": "name",
    "телефон": "phone",
    "авто (марка, модель, год при наличии)": "car",
    "авто": "car",
    "услуга/жалоба": "service_request",
    "тип услуги": "service_type",
    "желаемая дата записи": "preferred_date",
    "желаемое время записи": "preferred_time",
    "комментарий": "comment",
    "постоянный клиент": "regular_client",
    "свои материалы/запчасти": "own_parts",
    "статус": "status",
}


def _clean_value(value: str) -> str:
    value = value.strip().strip("`").strip()
    value = re.sub(r"\s+", " ", value)
    return value


def extract_lead_block(text: str) -> dict | None:
    if not text:
        return None
    match = DATA_BLOCK_RE.search(text)
    if not match:
        return None
    block = match.group(1).strip()
    if not block:
        return None

    result: dict[str, str] = {"raw_block": block}
    for raw_line in block.splitlines():
        line = raw_line.strip().lstrip("-* ").strip()
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        key_norm = key.strip().lower().replace("ё", "е")
        mapped = FIELD_MAP.get(key_norm)
        if not mapped:
            # fuzzy fallback
            for k, v in FIELD_MAP.items():
                if k in key_norm:
                    mapped = v
                    break
        if mapped:
            result[mapped] = _clean_value(value)
    # require minimal useful data
    if not any(result.get(k) for k in ("name", "phone", "service_request", "preferred_date", "preferred_time")):
        return None
    return result


def sanitize_for_log(text: str, limit: int = 300) -> str:
    text = re.sub(r"sk-[A-Za-z0-9_-]+", "sk-***", text)
    text = re.sub(r"\d{6,}:[A-Za-z0-9_-]{20,}", "<telegram-token>", text)
    text = re.sub(r"\+?\d[\d\s\-()]{8,}\d", "<phone>", text)
    text = text.replace("\n", " ").strip()
    return text[:limit]
