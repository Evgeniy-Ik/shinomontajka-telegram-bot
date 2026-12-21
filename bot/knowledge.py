import json
from pathlib import Path


def load_knowledge_base(path: Path) -> dict:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def format_knowledge_base(kb: dict) -> str:
    if not kb:
        return "База знаний недоступна."

    lines: list[str] = []
    for sheet, rows in kb.items():
        lines.append(f"## {sheet}")
        if not rows:
            lines.append("- (нет данных)")
            continue
        for row in rows:
            parts = [f"{k}: {v}" for k, v in row.items() if str(v).strip()]
            if parts:
                lines.append("- " + " | ".join(parts))
        lines.append("")
    return "\n".join(lines).strip()
