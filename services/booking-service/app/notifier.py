"""Synchronous HTTP call to the Notification Service.

Design decision (graceful degradation): a booking is the business-critical
transaction; the notification is not. If the Notification Service is slow or
down, the booking still succeeds, the failure is logged as a WARNING (which a
CloudWatch metric filter counts) and the user can still see the booking.
A message queue (Amazon SQS) would add guaranteed delivery; this is discussed
as future work in the report.
"""
import logging

import httpx

from .config import INTERNAL_API_KEY, NOTIFICATION_TIMEOUT_SECONDS, NOTIFICATION_URL, SERVICE_NAME

logger = logging.getLogger(SERVICE_NAME)


def send_notification(user_id: int, message: str, request_id: str) -> bool:
    try:
        r = httpx.post(
            f"{NOTIFICATION_URL}/api/notifications",
            json={"user_id": user_id, "message": message},
            headers={"X-Internal-Key": INTERNAL_API_KEY, "X-Request-ID": request_id},
            timeout=NOTIFICATION_TIMEOUT_SECONDS,
        )
        r.raise_for_status()
        return True
    except httpx.HTTPError as exc:
        logger.warning(f"notification failed: {exc.__class__.__name__}",
                       extra={"request_id": request_id})
        return False
