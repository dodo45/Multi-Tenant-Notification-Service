# Multi-Tenant Notification Service

A reliable, extensible notification service that supports multiple tenants, reusable templates, and multiple vendors per channel (EMAIL, SMS).

## Features

- **Multi-tenant**: Each request is associated with a tenant via `X-API-Key` header
- **Templates**: Create templates with `{{variable}}` placeholders, scoped per tenant
- **Async delivery**: API responds quickly; delivery is processed in the background
- **Delivery states**: QUEUED → SENT or FAILED
- **Retry with exponential backoff**: Configurable max retries
- **Rate limiting**: Per-tenant limits (configurable per API key)
- **Delivery tracking**: Persist attempts and status; fetch history via API
- **Multi-vendor**: Support multiple vendors per channel (try in priority order)

## Tech Stack

- **Python 3.12**, **FastAPI**, **SQLAlchemy**
- **PostgreSQL**
- **Redis** + **Celery** for async processing
- **Docker** for local development

## Quick Start

### 1. Start dependencies (PostgreSQL + Redis)

```bash
docker-compose up -d postgres redis
```

### 2. Create virtual environment and install deps

```bash
python -m venv venv
venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

### 3. Run migrations

```bash
alembic upgrade head
```

### 4. Seed sample data

```bash
python scripts/seed_db.py
```

This creates a tenant, API key, templates, and mock vendors. **Save the API key** printed to stdout.

### 5. Start API and worker

```bash
# Terminal 1 - API
uvicorn src.main:app --reload --port 8000

# Terminal 2 - Celery worker
celery -A src.celery_app worker -l info

# Terminal 3 (optional) - Celery beat for periodic pending check
celery -A src.celery_app beat -l info
```

### 6. Or run everything with Docker

```bash
docker-compose up -d
# Run migrations and seed manually against the api container or locally
```

## API Usage

All endpoints require `X-API-Key` header with your tenant's API key.

### Create a template

```bash
curl -X POST http://localhost:8000/api/v1/templates \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "Welcome", "channel": "EMAIL", "body": "Hello {{name}}, welcome!"}'
```

### Send notification (async)

```bash
curl -X POST http://localhost:8000/api/v1/notifications/send \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"template_id": 1, "recipient": "user@example.com", "variables": {"name": "Alice"}}'
```

Response: `{"notification_id": 1, "status": "QUEUED", "message": "Notification queued for delivery"}`

### Delivery history

```bash
curl "http://localhost:8000/api/v1/notifications/history?limit=10&offset=0" \
  -H "X-API-Key: YOUR_API_KEY"
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql://postgres:postgres@localhost:5432/notification_db` | PostgreSQL connection |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis for Celery |
| `MAX_RETRY_COUNT` | 5 | Max delivery retries |
| `RETRY_BASE_DELAY_SECONDS` | 60 | Base delay for exponential backoff |
| `RETRY_EXPONENTIAL_BASE` | 2.0 | Exponential multiplier |

## Built-in Vendors

| Vendor | Channel | Env vars |
|--------|---------|----------|
| **sendgrid_email** | EMAIL | `SENDGRID_API_KEY`, `SENDGRID_FROM_EMAIL` |
| **twilio_sms** | SMS | `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER` |
| mock_email, mock_sms | EMAIL, SMS | (fallbacks, no config) |

If real vendor credentials are missing, the system falls back to mock vendors (logs only).

## Adding Vendors

1. Create a class in `src/vendors/` extending `BaseVendor`
2. Implement `send_email` and/or `send_sms`
3. Register in `VENDOR_CLASSES` in `src/vendors/registry.py`
4. Insert a `Vendor` row in the DB with `channel`, `name`, `priority`, `config`

Vendors are tried in ascending `priority` order until one succeeds.

## Project Structure

```
src/
├── main.py           # FastAPI app
├── config.py         # Settings
├── database.py       # SQLAlchemy
├── celery_app.py     # Celery config
├── models/           # DB models
├── schemas/          # Pydantic
├── api/              # Routes
├── services/         # Business logic
├── vendors/          # Vendor adapters
└── workers/          # Celery tasks
```

## License

MIT
