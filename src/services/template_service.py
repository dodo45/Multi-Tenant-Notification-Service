"""Template service - CRUD and variable substitution."""
import re
from typing import Dict, Any

from sqlalchemy.orm import Session

from src.models import Template
from src.models.template import Channel
from src.schemas.template import TemplateCreate, TemplateUpdate


VARIABLE_PATTERN = re.compile(r"\{\{(\w+)\}\}")


def get_template_variables(body: str) -> list[str]:
    """Extract variable names from template body (e.g. {{name}} -> name)."""
    return VARIABLE_PATTERN.findall(body)


def render_template(body: str, variables: Dict[str, Any]) -> str:
    """Replace {{var}} placeholders with values. Missing vars become empty string."""
    def replacer(match):
        key = match.group(1)
        return str(variables.get(key, ""))
    return VARIABLE_PATTERN.sub(replacer, body)


def create_template(db: Session, tenant_id: int, data: TemplateCreate) -> Template:
    """Create a new template for tenant."""
    t = Template(
        tenant_id=tenant_id,
        name=data.name,
        channel=Channel(data.channel),
        body=data.body,
    )
    db.add(t)
    db.commit()
    db.refresh(t)
    return t


def get_template(db: Session, template_id: int, tenant_id: int) -> Template | None:
    """Get template by ID, scoped to tenant."""
    return db.query(Template).filter(
        Template.id == template_id,
        Template.tenant_id == tenant_id,
    ).first()


def list_templates(db: Session, tenant_id: int) -> list[Template]:
    """List all templates for tenant."""
    return db.query(Template).filter(Template.tenant_id == tenant_id).all()


def update_template(
    db: Session,
    template_id: int,
    tenant_id: int,
    data: TemplateUpdate,
) -> Template | None:
    """Update template. Returns None if not found."""
    t = get_template(db, template_id, tenant_id)
    if not t:
        return None
    if data.name is not None:
        t.name = data.name
    if data.body is not None:
        t.body = data.body
    db.commit()
    db.refresh(t)
    return t


def delete_template(db: Session, template_id: int, tenant_id: int) -> bool:
    """Delete template. Returns True if deleted."""
    t = get_template(db, template_id, tenant_id)
    if not t:
        return False
    db.delete(t)
    db.commit()
    return True
