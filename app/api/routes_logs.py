from fastapi import APIRouter, Query

from app.config import get_settings
from app.monitoring.audit import read_recent_logs


router = APIRouter(prefix="/logs", tags=["logs"])


@router.get("/recent")
def recent_logs(
    limit: int = Query(default=20, ge=1, le=200),
    kind: str = Query(default="audit", pattern="^(audit|alerts)$"),
) -> dict:
    settings = get_settings()
    target = settings.audit_log_file if kind == "audit" else settings.alert_log_file
    return {
        "count": limit,
        "kind": kind,
        "items": read_recent_logs(limit) if kind == "audit" else _read_alerts(target, limit),
    }


def _read_alerts(path, limit: int) -> list[dict]:
    if not path.exists():
        return []
    records = []
    for line in path.read_text(encoding="utf-8").splitlines()[-limit:]:
        if line.strip():
            try:
                records.append(__import__("json").loads(line))
            except Exception:
                records.append({"raw": line, "parse_error": True})
    return records
