"""Seed database with sample tenant, API key, templates, and vendors."""
import os
import sys

# Add project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from src.database import SessionLocal, init_db
from src.models import Tenant, ApiKey, Template, Vendor
from src.models.template import Channel
from src.services.auth import generate_api_key


def seed():
    init_db()
    db = SessionLocal()
    try:
        # Tenant
        tenant = db.query(Tenant).filter(Tenant.name == "Acme Corp").first()
        if not tenant:
            tenant = Tenant(name="Acme Corp")
            db.add(tenant)
            db.commit()
            db.refresh(tenant)
            print(f"Created tenant: {tenant.name} (id={tenant.id})")
        else:
            print(f"Tenant already exists: {tenant.name} (id={tenant.id})")

        # API Key
        ak = db.query(ApiKey).filter(ApiKey.tenant_id == tenant.id).first()
        if not ak:
            raw_key, key_hash = generate_api_key()
            ak = ApiKey(
                tenant_id=tenant.id,
                key_hash=key_hash,
                key_prefix=raw_key[:12],
                rate_limit=100,
            )
            db.add(ak)
            db.commit()
            print(f"\n*** API KEY (save this): {raw_key} ***\n")
        else:
            print("API key already exists for tenant")

        # Templates
        tpls = [
            {
                "name": "Welcome Email",
                "channel": Channel.EMAIL,
                "body": "Hello {{name}}, welcome! Your order {{order_id}} is confirmed.",
            },
            {
                "name": "Order SMS",
                "channel": Channel.SMS,
                "body": "Hi {{name}}, your order {{order_id}} has shipped.",
            },
        ]
        for t in tpls:
            exists = db.query(Template).filter(
                Template.tenant_id == tenant.id,
                Template.name == t["name"],
            ).first()
            if not exists:
                tpl = Template(
                    tenant_id=tenant.id,
                    name=t["name"],
                    channel=t["channel"],
                    body=t["body"],
                )
                db.add(tpl)
                print(f"Created template: {t['name']}")
        db.commit()

        # Vendors (real + mock fallbacks; lower priority = tried first)
        vendors_data = [
            (Channel.EMAIL, "sendgrid_email", -1),  # Real: SENDGRID_API_KEY, SENDGRID_FROM_EMAIL
            (Channel.EMAIL, "mock_email", 0),
            (Channel.EMAIL, "mock_email_secondary", 1),
            (Channel.SMS, "twilio_sms", -1),  # Real: TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER
            (Channel.SMS, "mock_sms", 0),
        ]
        for ch, name, priority in vendors_data:
            exists = db.query(Vendor).filter(
                Vendor.channel == ch, Vendor.name == name
            ).first()
            if not exists:
                v = Vendor(channel=ch, name=name, priority=priority, config="{}", is_active=True)
                db.add(v)
                print(f"Created vendor: {name} for {ch.value} (priority={priority})")
        db.commit()

        print("\nSeed complete. Use the API key above for X-API-Key header.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
