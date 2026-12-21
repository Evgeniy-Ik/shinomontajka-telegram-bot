import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

from openpyxl import Workbook, load_workbook


LOGGER = logging.getLogger(__name__)

EXCEL_COLUMNS = [
    "timestamp_utc",
    "telegram_user_id",
    "telegram_username",
    "telegram_chat_id",
    "chat_type",
    "name",
    "phone",
    "car",
    "service_request",
    "service_type",
    "preferred_date",
    "preferred_time",
    "comment",
    "regular_client",
    "own_parts",
    "status",
    "raw_block",
]


class LeadStorage:
    def __init__(self, excel_path: Path, state_path: Path):
        self.excel_path = excel_path
        self.state_path = state_path
        self._lock = Lock()
        self._ensure_excel()
        self._ensure_state()

    def _ensure_excel(self) -> None:
        if self.excel_path.exists():
            wb = load_workbook(self.excel_path)
            ws = wb.active
            headers = [c.value for c in ws[1]] if ws.max_row >= 1 else []
            if headers != EXCEL_COLUMNS:
                # Preserve existing file by creating a new compliant workbook only if empty/missing header
                if ws.max_row <= 1:
                    wb = Workbook()
                    ws = wb.active
                    ws.title = "Leads"
                    ws.append(EXCEL_COLUMNS)
                    wb.save(self.excel_path)
            return
        wb = Workbook()
        ws = wb.active
        ws.title = "Leads"
        ws.append(EXCEL_COLUMNS)
        wb.save(self.excel_path)

    def _ensure_state(self) -> None:
        if not self.state_path.exists():
            self.state_path.write_text(json.dumps({"bookings": []}, ensure_ascii=False, indent=2), encoding="utf-8")

    def _load_state(self) -> dict:
        try:
            return json.loads(self.state_path.read_text(encoding="utf-8"))
        except Exception:
            LOGGER.warning("State file corrupted, resetting: %s", self.state_path)
            return {"bookings": []}

    def _save_state(self, state: dict) -> None:
        self.state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")

    def append_lead(self, record: dict) -> None:
        row = [record.get(col, "") for col in EXCEL_COLUMNS]
        with self._lock:
            self._ensure_excel()
            wb = load_workbook(self.excel_path)
            ws = wb.active
            ws.append(row)
            wb.save(self.excel_path)

            state = self._load_state()
            bookings = state.setdefault("bookings", [])
            bookings.append({
                "timestamp_utc": record.get("timestamp_utc"),
                "telegram_user_id": record.get("telegram_user_id"),
                "name": record.get("name"),
                "phone": record.get("phone"),
                "preferred_date": record.get("preferred_date"),
                "preferred_time": record.get("preferred_time"),
                "service_request": record.get("service_request"),
                "status": record.get("status"),
            })
            # keep state bounded
            state["bookings"] = bookings[-500:]
            self._save_state(state)

    @staticmethod
    def now_utc_iso() -> str:
        return datetime.now(timezone.utc).isoformat(timespec="seconds")
