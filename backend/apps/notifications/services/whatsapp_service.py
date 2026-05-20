import logging

import httpx
from django.conf import settings

from apps.notifications.models import NotificationChannel, NotificationLog, NotificationStatus

logger = logging.getLogger(__name__)


class WhatsAppService:
    BASE_URL = "https://graph.facebook.com/v18.0"

    def send_text(self, phone: str, message: str, log: NotificationLog | None = None) -> bool:
        if not settings.WHATSAPP_ENABLED:
            logger.info("WhatsApp disabled. Would send to %s: %s", phone, message[:80])
            if log:
                log.status = NotificationStatus.SENT
                log.error_message = "Simulated (WHATSAPP_ENABLED=false)"
                log.save(update_fields=["status", "error_message"])
            return True

        phone_id = settings.WHATSAPP_PHONE_NUMBER_ID
        token = settings.WHATSAPP_API_TOKEN
        if not phone_id or not token:
            if log:
                log.status = NotificationStatus.FAILED
                log.error_message = "WhatsApp credentials not configured"
                log.save(update_fields=["status", "error_message"])
            return False

        # Normalize Nigerian phone to international format
        to = phone.lstrip("+")
        if to.startswith("0"):
            to = "234" + to[1:]

        url = f"{self.BASE_URL}/{phone_id}/messages"
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"body": message},
        }
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

        try:
            response = httpx.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            data = response.json()
            if log:
                log.status = NotificationStatus.SENT
                log.external_id = data.get("messages", [{}])[0].get("id", "")
                log.save(update_fields=["status", "external_id"])
            return True
        except Exception as exc:
            logger.exception("WhatsApp send failed")
            if log:
                log.status = NotificationStatus.FAILED
                log.error_message = str(exc)
                log.retry_count += 1
                log.save(update_fields=["status", "error_message", "retry_count"])
            return False
