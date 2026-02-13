"""FastAPI application entry point."""
from fastapi import FastAPI

from src.api.templates import router as templates_router
from src.api.notifications import router as notifications_router
from src.config import get_settings

settings = get_settings()

app = FastAPI(
    title="Multi-Tenant Notification Service",
    description="Send notifications using reusable templates with multi-vendor support.",
    version="1.0.0",
)

app.include_router(templates_router, prefix=settings.api_prefix)
app.include_router(notifications_router, prefix=settings.api_prefix)


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)
