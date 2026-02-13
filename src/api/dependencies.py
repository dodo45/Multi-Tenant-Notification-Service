"""FastAPI dependencies."""
from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session

from src.database import get_db
from src.models import Tenant, ApiKey
from src.services.auth import get_tenant_from_api_key
from src.services.rate_limiter import get_rate_limiter

API_KEY_HEADER = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_HEADER, auto_error=False)


def get_tenant_and_api_key(
    db: Session = Depends(get_db),
    api_key: str | None = Depends(api_key_header),
) -> tuple[Tenant, ApiKey]:
    """Validate API key and return tenant + api_key record. Raise 401 if invalid."""
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key. Provide X-API-Key header.",
        )
    result = get_tenant_from_api_key(db, api_key)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key.",
        )
    return result


def check_rate_limit(
    tenant_id: int,
    api_key_record: ApiKey,
) -> None:
    """Check rate limit for tenant. Raise 429 if exceeded."""
    limiter = get_rate_limiter(requests=100, window_seconds=60)
    tenant_str = str(tenant_id)
    limit = api_key_record.rate_limit
    allowed, retry_after = limiter.is_allowed(tenant_str, limit_override=limit)
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded.",
            headers={"Retry-After": str(retry_after or 60)},
        )
