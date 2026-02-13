"""Vendor registry - resolves vendors from DB and dispatches sends."""
import json
import logging
from typing import Optional

from sqlalchemy.orm import Session

from src.models import Vendor
from src.models.template import Channel
from src.models.notification import DeliveryStatus
from src.vendors.base import BaseVendor, SendResult
from src.vendors.mock import MockEmailVendor, MockSMSVendor
from src.vendors.sendgrid_email import SendGridEmailVendor
from src.vendors.twilio_sms import TwilioSMSVendor

logger = logging.getLogger(__name__)

# Map vendor name -> class
VENDOR_CLASSES: dict[str, type[BaseVendor]] = {
    "sendgrid_email": SendGridEmailVendor,
    "twilio_sms": TwilioSMSVendor,
    "mock_email": MockEmailVendor,
    "mock_email_secondary": MockEmailVendor,
    "mock_sms": MockSMSVendor,
}


def get_vendor_instance(vendor: Vendor) -> Optional[BaseVendor]:
    """Create vendor instance from DB record."""
    cls = VENDOR_CLASSES.get(vendor.name)
    if not cls:
        logger.warning("Unknown vendor: %s", vendor.name)
        return None
    return cls(vendor.config)


def get_vendors_for_channel(db: Session, channel: Channel) -> list[Vendor]:
    """Get active vendors for channel, ordered by priority."""
    return (
        db.query(Vendor)
        .filter(Vendor.channel == channel, Vendor.is_active == True)
        .order_by(Vendor.priority.asc())
        .all()
    )


def send_via_vendors(
    db: Session,
    channel: Channel,
    recipient: str,
    body: str,
    subject: Optional[str] = None,
) -> tuple[Optional[int], SendResult]:
    """
    Try each vendor in priority order until one succeeds.
    Returns (vendor_id, SendResult). vendor_id is None if all failed.
    """
    vendors = get_vendors_for_channel(db, channel)
    if not vendors:
        return None, SendResult(success=False, error_message="No active vendors for channel")

    last_error = ""
    for v in vendors:
        instance = get_vendor_instance(v)
        if not instance:
            continue
        try:
            if channel == Channel.EMAIL:
                result = instance.send_email(recipient, subject or "Notification", body)
            else:
                result = instance.send_sms(recipient, body)
            if result.success:
                return v.id, result
            last_error = result.error_message or "Unknown error"
            logger.warning("Vendor %s failed: %s", v.name, last_error)
        except Exception as e:
            last_error = str(e)
            logger.exception("Vendor %s exception: %s", v.name, e)
    return None, SendResult(success=False, error_message=last_error)
