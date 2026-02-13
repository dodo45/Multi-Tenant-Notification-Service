"""Mock vendor for development/testing - logs instead of sending."""
import logging
from src.vendors.base import BaseVendor, SendResult

logger = logging.getLogger(__name__)


class MockEmailVendor(BaseVendor):
    """Mock email vendor."""

    def send_email(self, to: str, subject: str, body: str) -> SendResult:
        logger.info("MOCK EMAIL: to=%s subject=%s body=%s", to, subject, body)
        return SendResult(success=True)

    def send_sms(self, to: str, body: str) -> SendResult:
        return SendResult(success=False, error_message="MockEmailVendor does not support SMS")


class MockSMSVendor(BaseVendor):
    """Mock SMS vendor."""

    def send_email(self, to: str, subject: str, body: str) -> SendResult:
        return SendResult(success=False, error_message="MockSMSVendor does not support EMAIL")

    def send_sms(self, to: str, body: str) -> SendResult:
        logger.info("MOCK SMS: to=%s body=%s", to, body)
        return SendResult(success=True)
