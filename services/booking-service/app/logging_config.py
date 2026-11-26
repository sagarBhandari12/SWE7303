"""Structured JSON logging.

Containers write one JSON object per line to stdout. On ECS the awslogs log
driver ships stdout to CloudWatch Logs, where CloudWatch Logs Insights can
query fields such as level, path, status and request_id across all services.
"""
import json
import logging
import sys
from datetime import datetime, timezone

from .config import SERVICE_NAME, VERSION


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "service": SERVICE_NAME,
            "version": VERSION,
            "message": record.getMessage(),
        }
        # Extra fields passed with logger.info(..., extra={...})
        for key in ("request_id", "method", "path", "status", "duration_ms"):
            if hasattr(record, key):
                payload[key] = getattr(record, key)
        return json.dumps(payload)


def configure_logging() -> logging.Logger:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    logger = logging.getLogger(SERVICE_NAME)
    logger.handlers = [handler]
    logger.setLevel(logging.INFO)
    logger.propagate = False
    return logger
