FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run migrations on startup (optional - can be done separately)
# CMD alembic upgrade head && uvicorn src.main:app --host 0.0.0.0 --port 8000
