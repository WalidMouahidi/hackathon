from __future__ import annotations

import json
import socket
import ssl
from typing import Any

from app.config import get_settings
from app.monitoring.logger import get_logger

logger = get_logger("citadel.siem")


def extract_iocs(event: dict[str, Any]) -> list[str]:
    iocs: list[str] = []
    for reason in event.get("input_reasons", []):
        if isinstance(reason, str):
            iocs.append(reason)

    output_reasons = event.get("output_blocked_reasons", [])
    for reason in output_reasons:
        if isinstance(reason, str):
            iocs.append(reason)

    if event.get("rate_limited"):
        iocs.append("rate_limit")
    if float(event.get("input_risk_score", 0.0)) >= 0.75:
        iocs.append("high_risk_prompt")
    if event.get("final_status") == "blocked":
        iocs.append("blocked_interaction")

    return list(dict.fromkeys(iocs))


def should_alert(event: dict[str, Any]) -> bool:
    settings = get_settings()
    return (
        settings.siem_enabled
        and (
            event.get("final_status") == "blocked"
            or event.get("rate_limited")
            or float(event.get("input_risk_score", 0.0)) >= settings.siem_min_risk_score
        )
    )


def _build_message(event: dict[str, Any]) -> str:
    settings = get_settings()
    enriched = dict(event)
    enriched["iocs"] = extract_iocs(event)
    enriched["siem_tag"] = settings.siem_tag
    return json.dumps(enriched, ensure_ascii=False)


def forward_event_to_siem(event: dict[str, Any]) -> bool:
    settings = get_settings()
    if not should_alert(event) or not settings.siem_host:
        return False

    message = _build_message(event).encode("utf-8")

    try:
        if settings.siem_protocol.lower() == "tcp":
            with socket.create_connection(
                (settings.siem_host, settings.siem_port),
                timeout=settings.siem_timeout_seconds,
            ) as sock:
                sock.sendall(message + b"\n")
        elif settings.siem_protocol.lower() == "tls":
            context = ssl.create_default_context()
            if not settings.siem_verify_tls:
                context.check_hostname = False
                context.verify_mode = ssl.CERT_NONE
            with socket.create_connection(
                (settings.siem_host, settings.siem_port),
                timeout=settings.siem_timeout_seconds,
            ) as raw_sock:
                with context.wrap_socket(raw_sock, server_hostname=settings.siem_host) as sock:
                    sock.sendall(message + b"\n")
        else:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.settimeout(settings.siem_timeout_seconds)
                sock.sendto(message, (settings.siem_host, settings.siem_port))
        return True
    except Exception as exc:  # pragma: no cover
        logger.warning("Failed to forward event to SIEM", extra={"error": str(exc)})
        return False

