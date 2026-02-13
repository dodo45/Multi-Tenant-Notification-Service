"""Celery tasks for notification delivery."""
from datetime import datetime, timedelta
import logging

from src.celery_app import celery_app
from sqlalchemy import create_engine, and_, or_
from sqlalchemy.orm import sessionmaker

from src.config import get_settings
from src.models import Notification, Template, DeliveryAttempt
from src.models.notification import DeliveryStatus
from src.models.template import Channel
from src.services.template_service import render_template
from src.vendors.registry import send_via_vendors

logger = logging.getLogger(__name__)

settings = get_settings()
engine = create_engine(settings.database_url, pool_pre_ping=True)
Session = sessionmaker(bind=engine)


def _retry_delay(retry_count: int) -> float:
    """Exponential backoff: base * (exp_base ^ retry_count), capped at max."""
    delay = settings.retry_base_delay_seconds * (
        settings.retry_exponential_base ** retry_count
    )
    return min(delay, settings.retry_max_delay_seconds)


@celery_app.task(bind=True, max_retries=3)
def process_notification(self, notification_id: int):
    """
    Process a single notification: render template, try vendors, update status.
    On failure, schedule retry with exponential backoff.
    """
    db = Session()
    try:
        n = db.query(Notification).filter(Notification.id == notification_id).first()
        if not n:
            logger.warning("Notification %s not found", notification_id)
            return
        if n.status == DeliveryStatus.SENT:
            logger.info("Notification %s already sent", notification_id)
            return

        tpl = db.query(Template).filter(Template.id == n.template_id).first()
        if not tpl:
            n.status = DeliveryStatus.FAILED
            n.error_message = "Template not found"
            db.commit()
            return

        body = render_template(tpl.body, n.variables or {})
        subject = "Notification"  # Could be from template in future

        vendor_id, result = send_via_vendors(
            db, tpl.channel, n.recipient, body, subject
        )

        # Record delivery attempt
        attempt = DeliveryAttempt(
            notification_id=n.id,
            vendor_id=vendor_id,
            status=DeliveryStatus.SENT if result.success else DeliveryStatus.FAILED,
            error_message=result.error_message,
        )
        db.add(attempt)

        if result.success:
            n.status = DeliveryStatus.SENT
            n.vendor_id = vendor_id
            n.sent_at = datetime.utcnow()
            n.error_message = None
            n.next_retry_at = None
            logger.info("Notification %s sent via vendor %s", notification_id, vendor_id)
        else:
            n.retry_count += 1
            n.error_message = result.error_message
            if n.retry_count < n.max_retries:
                delay = _retry_delay(n.retry_count)
                n.next_retry_at = datetime.utcnow() + timedelta(seconds=delay)
                n.status = DeliveryStatus.QUEUED
                db.commit()
                # Schedule retry
                process_notification.apply_async(
                    args=[notification_id],
                    countdown=delay,
                )
                logger.info(
                    "Notification %s failed, retry %s/%s in %ss",
                    notification_id,
                    n.retry_count,
                    n.max_retries,
                    delay,
                )
            else:
                n.status = DeliveryStatus.FAILED
                n.next_retry_at = None
                logger.warning(
                    "Notification %s failed permanently after %s retries",
                    notification_id,
                    n.retry_count,
                )
        db.commit()
    finally:
        db.close()


@celery_app.task
def process_pending_notifications():
    """
    Periodic task: find QUEUED notifications that are ready (including retries)
    and dispatch process_notification for each.
    """
    db = Session()
    try:
        now = datetime.utcnow()
        pending = (
            db.query(Notification)
            .filter(
                Notification.status == DeliveryStatus.QUEUED,
                or_(
                    Notification.next_retry_at.is_(None),
                    Notification.next_retry_at <= now,
                ),
            )
            .limit(100)
            .all()
        )
        for n in pending:
            process_notification.delay(n.id)
        if pending:
            logger.info("Queued %s notifications for processing", len(pending))
    finally:
        db.close()
