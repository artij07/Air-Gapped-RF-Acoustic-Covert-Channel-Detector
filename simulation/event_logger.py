
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = ROOT / "logs"
LOG_FILE = LOG_DIR / "detection.log"


class JsonFormatter(logging.Formatter):
    """Format log records as structured JSON."""

    def format(self, record):
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "severity": record.levelname,
            "logger": record.name,
            "message": record.getMessage()
        }

        if hasattr(record, "subsystem"):
            entry["subsystem"] = record.subsystem

        if hasattr(record, "status"):
            entry["status"] = record.status

        if hasattr(record, "details"):
            entry["details"] = record.details

        return json.dumps(entry)


def get_logger(name="AetherHound"):
    """Create or return a centralized file logger."""

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:
        handler = logging.FileHandler(
            LOG_FILE,
            encoding="utf-8"
        )
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)

    return logger


def log_event(
    logger,
    message,
    subsystem="SYSTEM",
    status="INFO",
    severity=logging.INFO,
    details=None
):
    """Write a structured detection event."""

    logger.log(
        severity,
        message,
        extra={
            "subsystem": subsystem,
            "status": status,
            "details": details or {}
        }
    )
