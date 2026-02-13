"""Notification and delivery tracking models."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum as SAEnum, Text, JSON
from sqlalchemy.orm import relationship
import enum

from src.database import Base


class DeliveryStatus(str, enum.Enum):
    """Delivery status for a notification."""

    QUEUED = "QUEUED"
    SENT = "SENT"
    FAILED = "FAILED"


class Notification(Base):
    """Notification request - one per send request."""

    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    template_id = Column(Integer, ForeignKey("templates.id", ondelete="RESTRICT"), nullable=False)
    recipient = Column(String(512), nullable=False)  # email or phone
    variables = Column(JSON, default=dict, nullable=False)  # {"name": "John", "order_id": "123"}
    status = Column(SAEnum(DeliveryStatus, native_enum=False), default=DeliveryStatus.QUEUED, nullable=False)
    retry_count = Column(Integer, default=0, nullable=False)
    max_retries = Column(Integer, default=5, nullable=False)
    error_message = Column(Text, nullable=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    sent_at = Column(DateTime, nullable=True)
    next_retry_at = Column(DateTime, nullable=True)  # For exponential backoff

    tenant = relationship("Tenant", backref="notifications")
    template = relationship("Template", backref="notifications")
    vendor = relationship("Vendor", foreign_keys=[vendor_id])
    delivery_attempts = relationship(
        "DeliveryAttempt",
        back_populates="notification",
        order_by="DeliveryAttempt.created_at",
    )


class DeliveryAttempt(Base):
    """Individual delivery for email and sms attempt for audit trail and retry tracking."""

    __tablename__ = "delivery_attempts"

    id = Column(Integer, primary_key=True, index=True)
    notification_id = Column(Integer, ForeignKey("notifications.id", ondelete="CASCADE"), nullable=False)
    vendor_id = Column(Integer, ForeignKey("vendors.id", ondelete="SET NULL"), nullable=True)
    status = Column(SAEnum(DeliveryStatus, native_enum=False), nullable=False)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    notification = relationship("Notification", back_populates="delivery_attempts")
    vendor = relationship("Vendor", back_populates="delivery_attempts")
