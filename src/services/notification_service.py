"""Notification service - create notifications and queue for delivery."""
from sqlalchemy.orm import Session

from src.models import Notification
from src.models.notification import DeliveryStatus
from src.services.template_service import get_template


def create_notification(
    db: Session,
    tenant_id: int,
    template_id: int,
    recipient: str,
    variables: dict,
    max_retries: int,
) -> Notification | None:
    """
    Create notification record and queue for delivery. Returns None if template not found.
    """
    tpl = get_template(db, template_id, tenant_id)
    if not tpl:
        return None
    n = Notification(
        tenant_id=tenant_id,
        template_id=template_id,
        recipient=recipient,
        variables=variables,
        status=DeliveryStatus.QUEUED,
        max_retries=max_retries,
    )
    db.add(n)
    db.commit()
    db.refresh(n)
    return n


def get_notification(db: Session, notification_id: int, tenant_id: int) -> Notification | None:
    """Get notification by ID, scoped to tenant."""
    return db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.tenant_id == tenant_id,
    ).first()


def list_delivery_history(
    db: Session,
    tenant_id: int,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Notification], int]:
    """List delivery history for tenant with pagination. Returns (items, total)."""
    q = db.query(Notification).filter(Notification.tenant_id == tenant_id)
    total = q.count()
    items = q.order_by(Notification.created_at.desc()).offset(offset).limit(limit).all()
    return items, total
