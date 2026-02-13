"""Authentication service - validates API keys and returns tenant context."""
import hashlib
import secrets
from typing import Optional

from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session

from src.models import Tenant, ApiKey

API_KEY_HEADER = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_HEADER, auto_error=False)


def hash_api_key(key: str) -> str:
    """Hash API key for storage/comparison."""
    return hashlib.sha256(key.encode()).hexdigest()


def generate_api_key(prefix: str = "nt_") -> tuple[str, str]:
    """Generate new API key. Returns (raw_key, key_hash)."""
    raw = f"{prefix}{secrets.token_urlsafe(32)}"
    return raw, hash_api_key(raw)


def get_tenant_from_api_key(db: Session, api_key: str) -> Optional[tuple[Tenant, ApiKey]]:
    """Validate API key and return (tenant, api_key_record) or None."""
    if not api_key:
        return None
    key_hash = hash_api_key(api_key)
    ak = db.query(ApiKey).filter(ApiKey.key_hash == key_hash).first()
    if not ak:
        return None
    tenant = db.query(Tenant).filter(Tenant.id == ak.tenant_id).first()
    if not tenant:
        return None
    return tenant, ak


def require_tenant(
    api_key: Optional[str] = Security(api_key_header),
) -> str:
    """Dependency placeholder - actual validation in route with db session."""
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key. Provide X-API-Key header.",
        )
    return api_key
