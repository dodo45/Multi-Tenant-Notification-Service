"""Run the notification service in standalone mode (no Docker/Postgres/Redis)."""
import os
import sys

# Ensure .env is loaded before any imports
if os.path.exists(".env"):
    with open(".env") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

from src.config import get_settings

def main():
    settings = get_settings()
    if "sqlite" in settings.database_url:
        print("Initializing database and seeding...")
        import subprocess
        subprocess.run(
            [sys.executable, "scripts/seed_db.py"],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            check=True,
        )
        print("Starting API server at http://127.0.0.1:8000")
        print("Docs: http://127.0.0.1:8000/docs")
        import uvicorn
        uvicorn.run("src.main:app", host="127.0.0.1", port=8000)
    else:
        print("Use DATABASE_URL=sqlite:///./notification.db for standalone mode")
        sys.exit(1)


if __name__ == "__main__":
    main()
