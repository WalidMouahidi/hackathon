import json
from pathlib import Path
from typing import Any

from app.config import get_settings
from app.monitoring.logger import get_logger
from app.monitoring.siem import extract_iocs, forward_event_to_siem, should_alert

logger = get_logger("citadel.audit")


def write_audit_log(event: dict[str, Any]) -> None:
    settings = get_settings()
    enriched_event = dict(event)
    enriched_event["iocs"] = extract_iocs(enriched_event)
    enriched_event["siem_forwarded"] = forward_event_to_siem(enriched_event) if should_alert(enriched_event) else False

    path = settings.audit_log_file
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(enriched_event, ensure_ascii=False) + "\n")

    if should_alert(enriched_event):
        settings.alert_log_file.parent.mkdir(parents=True, exist_ok=True)
        with settings.alert_log_file.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(enriched_event, ensure_ascii=False) + "\n")


def read_recent_logs(limit: int = 20) -> list[dict[str, Any]]:
    settings = get_settings()
    path: Path = settings.audit_log_file
    if not path.exists():
        return []

    records: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines()[-limit:]:
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            logger.warning("Invalid JSON log line encountered", extra={"line": line})
            records.append({"raw": line, "parse_error": True})
    return records
