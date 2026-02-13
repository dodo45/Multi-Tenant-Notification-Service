"""Template API routes."""
from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy.orm import Session

from src.database import get_db
from src.api.dependencies import get_tenant_and_api_key
from src.models import Tenant, ApiKey
from src.schemas.template import TemplateCreate, TemplateResponse, TemplateUpdate
from src.services.template_service import (
    create_template,
    get_template,
    list_templates,
    update_template,
    delete_template,
)

router = APIRouter(prefix="/templates", tags=["templates"])


@router.post("", response_model=TemplateResponse)
def create(
    data: TemplateCreate,
    db: Session = Depends(get_db),
    tenant_ak: tuple[Tenant, ApiKey] = Depends(get_tenant_and_api_key),
):
    tenant, _ = tenant_ak
    return create_template(db, tenant.id, data)


@router.get("", response_model=list[TemplateResponse])
def list_all(
    db: Session = Depends(get_db),
    tenant_ak: tuple[Tenant, ApiKey] = Depends(get_tenant_and_api_key),
):
    tenant, _ = tenant_ak
    return list_templates(db, tenant.id)


@router.get("/{template_id}", response_model=TemplateResponse)
def get(
    template_id: int,
    db: Session = Depends(get_db),
    tenant_ak: tuple[Tenant, ApiKey] = Depends(get_tenant_and_api_key),
):
    tenant, _ = tenant_ak
    t = get_template(db, template_id, tenant.id)
    if not t:
        raise HTTPException(status_code=404, detail="Template not found")
    return t


@router.patch("/{template_id}", response_model=TemplateResponse)
def update(
    template_id: int,
    data: TemplateUpdate,
    db: Session = Depends(get_db),
    tenant_ak: tuple[Tenant, ApiKey] = Depends(get_tenant_and_api_key),
):
    tenant, _ = tenant_ak
    t = update_template(db, template_id, tenant.id, data)
    if not t:
        raise HTTPException(status_code=404, detail="Template not found")
    return t


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(
    template_id: int,
    db: Session = Depends(get_db),
    tenant_ak: tuple[Tenant, ApiKey] = Depends(get_tenant_and_api_key),
):
    tenant, _ = tenant_ak
    if not delete_template(db, template_id, tenant.id):
        raise HTTPException(status_code=404, detail="Template not found")
