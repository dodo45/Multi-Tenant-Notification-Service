"""SendGrid vendor for real email delivery."""
import logging
import os

import httpx

from src.vendors.base import BaseVendor, SendResult

logger = logging.getLogger(__name__)


class SendGridEmailVendor(BaseVendor):
    """
    Real email vendor using SendGrid v3 API.

    Required env vars:
      - SENDGRID_API_KEY
      - SENDGRID_FROM_EMAIL
    """

    SEND_URL = "https://api.sendgrid.com/v3/mail/send"

    def send_email(self, to: str, subject: str, body: str) -> SendResult:
        api_key = self.config.get("api_key") or os.getenv("SENDGRID_API_KEY")
        from_email = self.config.get("from_email") or os.getenv("SENDGRID_FROM_EMAIL")

        if not api_key or not from_email:
            return SendResult(
                success=False,
                error_message="SendGrid not configured (api_key/from_email or env SENDGRID_API_KEY/SENDGRID_FROM_EMAIL)",
            )

        payload = {
            "personalizations": [{"to": [{"email": to}]}],
            "from": {"email": from_email},
            "subject": subject,
            "content": [{"type": "text/plain", "value": body}],
        }

        try:
            resp = httpx.post(
                self.SEND_URL,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=10.0,
            )
            if resp.status_code == 202:
                return SendResult(success=True)

            logger.warning("SendGrid error %s: %s", resp.status_code, resp.text[:500])
            return SendResult(
                success=False,
                error_message=f"SendGrid HTTP {resp.status_code}: {resp.text[:200]}",
            )
        except Exception as exc:
            logger.exception("SendGrid exception: %s", exc)
            return SendResult(success=False, error_message=str(exc))

    def send_sms(self, to: str, body: str) -> SendResult:
        return SendResult(
            success=False,
            error_message="SendGridEmailVendor does not support SMS",
        )
