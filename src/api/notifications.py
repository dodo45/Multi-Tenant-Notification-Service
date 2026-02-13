"""Notification API routes."""
from fastapi import APIRouter, Depends, HTTPException, Query

from sqlalchemy.orm import Session

from src.database import get_db
from src.config import get_settings
from src.api.dependencies import get_tenant_and_api_key, check_rate_limit
from src.models import Tenant, ApiKey
from src.schemas.notification import (
    SendNotificationRequest,
    SendNotificationResponse,
    DeliveryHistoryResponse,
    DeliveryHistoryItem,
)
from src.services.notification_service import (
    create_notification,
    list_delivery_history,
)
from src.workers.tasks import process_notification

router = APIRouter(prefix="/notifications", tags=["notifications"])
settings = get_settings()


@router.post("/send", response_model=SendNotificationResponse)
def send(
    data: SendNotificationRequest,
    db: Session = Depends(get_db),
    tenant_ak: tuple[Tenant, ApiKey] = Depends(get_tenant_and_api_key),
):
    tenant, api_key = tenant_ak
    check_rate_limit(tenant.id, api_key)

    n = create_notification(
        db,
        tenant_id=tenant.id,
        template_id=data.template_id,
        recipient=data.recipient,
        variables=data.variables,
        max_retries=settings.max_retry_count,
    )
    if not n:
        raise HTTPException(status_code=404, detail="Template not found")

    # Queue for async processing
    process_notification.delay(n.id)

    return SendNotificationResponse(
        notification_id=n.id,
        status="QUEUED",
        message="Notification queued for delivery",
    )


@router.get("/history", response_model=DeliveryHistoryResponse)
def delivery_history(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    tenant_ak: tuple[Tenant, ApiKey] = Depends(get_tenant_and_api_key),
):
    tenant, _ = tenant_ak
    items, total = list_delivery_history(db, tenant.id, limit=limit, offset=offset)
    return DeliveryHistoryResponse(
        items=[DeliveryHistoryItem.model_validate(i) for i in items],
        total=total,
    )
