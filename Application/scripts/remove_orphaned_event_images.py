"""
Remove event_images rows whose files are missing on disk (404s).
Run from cedat_code/Gallery:  python scripts/remove_orphaned_event_images.py
"""
import sys
import os

# Ensure app is importable when run as script
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models.event import EventImage

# These 4 image_urls return 404 – files are not in cedat_code/uploads/events/
ORPHANED_URLS = [
    "/uploads/events/6da212bd-2cc9-4f81-bcca-1395dccab4bc.jpg",
    "/uploads/events/71b5a5f1-9478-4e7d-9eaa-cc93c4ffabb5.jpeg",
    "/uploads/events/c065af9c-b054-4d1a-a6cf-6156e2c9cfee.jpg",
    "/uploads/events/cea0b6ce-75ea-4b2b-92eb-741dced52a32.jpg",
]


def main():
    db = SessionLocal()
    try:
        deleted = 0
        for url in ORPHANED_URLS:
            n = db.query(EventImage).filter(EventImage.image_url == url).delete()
            deleted += n
        db.commit()
        print(f"Removed {deleted} orphaned event_images. Restart the backend and refresh the app.")
    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
