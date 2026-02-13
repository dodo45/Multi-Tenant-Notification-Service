"""Notification schemas."""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class SendNotificationRequest(BaseModel):
    template_id: int
    recipient: str = Field(..., max_length=512)
    variables: Dict[str, Any] = Field(default_factory=dict)


class SendNotificationResponse(BaseModel):
    notification_id: int
    status: str = "QUEUED"
    message: str = "Notification queued for delivery"




class DeliveryHistoryItem(BaseModel):
    id: int
    template_id: int
    recipient: str
    status: str
    retry_count: int
    error_message: Optional[str] = None
    created_at: datetime
    sent_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DeliveryHistoryResponse(BaseModel):
    items: list[DeliveryHistoryItem]
    total: int
