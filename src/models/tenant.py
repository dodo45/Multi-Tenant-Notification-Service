"""Tenant and API key models."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Integer as SAInteger
from sqlalchemy.orm import relationship

from src.database import Base


class Tenant(Base):
    """Multi-tenant organization."""

    __tablename__ = "tenants"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    api_keys = relationship("ApiKey", back_populates="tenant", cascade="all, delete-orphan")


class ApiKey(Base):
    """API key for tenant authentication and rate limiting."""

    __tablename__ = "api_keys"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    key_hash = Column(String(255), nullable=False, unique=True)  # Store hashed key
    key_prefix = Column(String(16), nullable=False)  # e.g. "nt_abc" for display
    rate_limit = Column(SAInteger, default=100, nullable=False)  # requests per window
    created_at = Column(DateTime, default=datetime.utcnow)

    tenant = relationship("Tenant", back_populates="api_keys")
