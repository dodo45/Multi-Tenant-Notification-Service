"""Twilio vendor for real SMS delivery."""
import base64
import logging
import os
from urllib.parse import urlencode

import httpx

from src.vendors.base import BaseVendor, SendResult

logger = logging.getLogger(__name__)


class TwilioSMSVendor(BaseVendor):
    """
    Real SMS vendor using Twilio REST API.

    Required env vars (or config keys):
      - TWILIO_ACCOUNT_SID
      - TWILIO_AUTH_TOKEN
      - TWILIO_PHONE_NUMBER
    """

    BASE_URL = "https://api.twilio.com/2010-04-01"

    def send_email(self, to: str, subject: str, body: str) -> SendResult:
        return SendResult(
            success=False,
            error_message="TwilioSMSVendor does not support EMAIL",
        )

    def send_sms(self, to: str, body: str) -> SendResult:
        account_sid = self.config.get("account_sid") or os.getenv("TWILIO_ACCOUNT_SID")
        auth_token = self.config.get("auth_token") or os.getenv("TWILIO_AUTH_TOKEN")
        from_phone = self.config.get("from_phone") or os.getenv("TWILIO_PHONE_NUMBER")

        if not account_sid or not auth_token or not from_phone:
            return SendResult(
                success=False,
                error_message="Twilio not configured (account_sid/auth_token/from_phone or env TWILIO_ACCOUNT_SID/TWILIO_AUTH_TOKEN/TWILIO_PHONE_NUMBER)",
            )

        url = f"{self.BASE_URL}/Accounts/{account_sid}/Messages.json"
        auth = base64.b64encode(f"{account_sid}:{auth_token}".encode()).decode()
        data = urlencode({"To": to, "From": from_phone, "Body": body})

        try:
            resp = httpx.post(
                url,
                headers={
                    "Authorization": f"Basic {auth}",
                    "Content-Type": "application/x-www-form-urlencoded",
                },
                content=data,
                timeout=10.0,
            )
            if resp.status_code in (200, 201):
                return SendResult(success=True)

            logger.warning("Twilio error %s: %s", resp.status_code, resp.text[:500])
            return SendResult(
                success=False,
                error_message=f"Twilio HTTP {resp.status_code}: {resp.text[:200]}",
            )
        except Exception as exc:
            logger.exception("Twilio exception: %s", exc)
            return SendResult(success=False, error_message=str(exc))
