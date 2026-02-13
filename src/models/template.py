"""Template model."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum as SAEnum
from sqlalchemy.orm import relationship
import enum

from src.database import Base


class Channel(str, enum.Enum):
    """Notification channel."""

    EMAIL = "EMAIL"
    SMS = "SMS"


class Template(Base):
    """Reusable notification template with variable placeholders."""

    __tablename__ = "templates"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    channel = Column(SAEnum(Channel, native_enum=False), nullable=False)
    body = Column(String(4096), nullable=False)  # Supports {{variable}} placeholders
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    tenant = relationship("Tenant", backref="templates")
