import logging
import time

import httpx
from django.conf import settings

from apps.notifications.models import NotificationStatus

logger = logging.getLogger(__name__)

MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 2


class SMSService:
    """Termii SMS with exponential backoff retries."""

    BASE_URL = "https://api.ng.termii.com/api/sms/send"

    @staticmethod
    def normalize_phone(phone: str) -> str:
        to = phone.lstrip("+").strip()
        if to.startswith("0"):
            to = "234" + to[1:]
        return to

    def send(self, phone: str, message: str, log=None) -> bool:
        if not settings.SMS_ENABLED:
            logger.info("SMS disabled. Would send to %s", phone)
            if log:
                log.status = NotificationStatus.SENT
                log.error_message = "Simulated (SMS_ENABLED=false)"
                log.save(update_fields=["status", "error_message"])
            return True

        api_key = settings.TERMII_API_KEY
        if not api_key:
            if log:
                log.status = NotificationStatus.FAILED
                log.error_message = "Termii API key not configured"
                log.save(update_fields=["status", "error_message"])
            return False

        payload = {
            "to": self.normalize_phone(phone),
            "from": settings.TERMII_SENDER_ID,
            "sms": message,
            "type": "plain",
            "channel": "generic",
            "api_key": api_key,
        }

        last_error = ""
        for attempt in range(MAX_RETRIES):
            try:
                if log and attempt > 0:
                    log.status = NotificationStatus.RETRYING
                    log.retry_count = attempt
                    log.save(update_fields=["status", "retry_count"])

                response = httpx.post(self.BASE_URL, json=payload, timeout=30)
                response.raise_for_status()
                if log:
                    log.status = NotificationStatus.SENT
                    log.error_message = ""
                    log.retry_count = attempt
                    log.save(update_fields=["status", "error_message", "retry_count"])
                return True
            except Exception as exc:
                last_error = str(exc)
                logger.warning("SMS attempt %s failed: %s", attempt + 1, exc)
                if attempt < MAX_RETRIES - 1:
                    time.sleep(RETRY_DELAY_SECONDS * (attempt + 1))

        logger.exception("SMS send failed after retries")
        if log:
            log.status = NotificationStatus.FAILED
            log.error_message = last_error
            log.retry_count = MAX_RETRIES
            log.save(update_fields=["status", "error_message", "retry_count"])
        return False
