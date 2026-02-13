"""Template schemas."""
from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime


class TemplateBase(BaseModel):
    name: str
    channel: str = Field(..., pattern="^(EMAIL|SMS)$")
    body: str = Field(..., max_length=4096)


class TemplateCreate(TemplateBase):
    pass


class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    body: Optional[str] = Field(None, max_length=4096)


class TemplateResponse(TemplateBase):
    id: int
    tenant_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
