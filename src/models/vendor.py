"""Vendor model for multi-vendor support per channel."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Enum as SAEnum, Boolean, Text
from sqlalchemy.orm import relationship

from src.database import Base
from src.models.template import Channel


class Vendor(Base):
    """Vendor/provider for sending notifications (e.g. SendGrid, Twilio)."""

    __tablename__ = "vendors"

    id = Column(Integer, primary_key=True, index=True)
    channel = Column(SAEnum(Channel, native_enum=False), nullable=False)
    name = Column(String(255), nullable=False)  # e.g. "sendgrid", "twilio"
    priority = Column(Integer, default=0, nullable=False)  # Lower = try first
    config = Column(Text, nullable=True)  # JSON config (API keys, endpoints)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    delivery_attempts = relationship("DeliveryAttempt", back_populates="vendor")
