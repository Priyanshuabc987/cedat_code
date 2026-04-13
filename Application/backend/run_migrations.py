"""
Create all tables, run migrations, and optionally seed.
Usage: python run_migrations.py
Run from backend directory with venv activated.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import all models so Base.metadata knows about them before create_all
from app.models import Member, Event, EventImage, EventRegistration, HeroImage, GalleryImage, ContentSetting  # noqa: F401

from app.database import engine, Base
from app.core.migrations import run_migrations


def ensure_database_exists():
    """Create database if it does not exist (MySQL only)."""
    from urllib.parse import urlparse, urlunparse
    from sqlalchemy import create_engine, text

    from app.config import settings

    url = getattr(settings, "DATABASE_URL", "") or os.environ.get("DATABASE_URL", "")
    if "mysql" not in url.lower() and "pymysql" not in url.lower():
        return

    parsed = urlparse(url)
    path_parts = parsed.path.lstrip("/").split("?")[0].split("/")
    db_name = path_parts[0] if path_parts else ""
    if not db_name:
        return

    # Connect without database (use empty path or /)
    base_url = urlunparse((parsed.scheme, parsed.netloc, "/", "", parsed.query or "", ""))
    try:
        eng = create_engine(base_url, connect_args={"charset": "utf8mb4", "connect_timeout": 10})
        with eng.connect() as conn:
            conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
            conn.commit()
        eng.dispose()
        print(f"Database '{db_name}' exists or was created.")
    except Exception as e:
        print(f"Note: Could not ensure database exists: {e}")


def main():
    print("Ensuring database exists...")
    ensure_database_exists()

    print("Creating tables from models...")
    Base.metadata.create_all(bind=engine)
    print("Tables created.")

    print("Running migrations...")
    run_migrations()
    print("Migrations completed.")

    # Seed if no admin exists
    try:
        from app.database import SessionLocal
        from app.models.member import Member

        db = SessionLocal()
        admin = db.query(Member).filter(Member.email == "admin@cedat.org").first()
        db.close()
        if not admin:
            print("No admin found. Running seed...")
            from seed_sample_events import main as seed_main

            seed_main()
        else:
            print("Admin exists. Skipping seed.")
    except Exception as e:
        print(f"Seed check/skip: {e}")

    print("Done.")


if __name__ == "__main__":
    main()
