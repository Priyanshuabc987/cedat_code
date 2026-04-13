"""
Script to add events to the database.
Usage: python scripts/add_event.py
Or via Docker: docker exec cedat-backend python scripts/add_event.py
"""
import os
import sys
import uuid
from datetime import datetime, timezone

# Ensure app is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if os.path.exists(os.path.join(os.path.dirname(__file__), '..', 'backend')):
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.database import SessionLocal
from app.models.member import Member
from app.models.event import Event, EventStatus

# Admin email to use as creator (default)
ADMIN_EMAIL = "admin@cedat.org"


def add_event(
    title: str,
    description: str = None,
    event_date: datetime = None,
    location: str = None,
    featured_image_url: str = None,
    is_featured: bool = False,
    category: str = None,
    theme: str = None,
    status: str = "published",
    created_by_email: str = ADMIN_EMAIL
):
    """
    Add an event to the database.
    
    Args:
        title: Event title (required)
        description: Event description
        event_date: Event date/time (datetime object, required)
        location: Event location
        featured_image_url: URL to featured image
        is_featured: Whether event is featured
        category: Event category (e.g., Workshop, Networking, Conference, Meetup)
        theme: Event theme (e.g., Tech, Finance, Sustainability)
        status: Event status ("draft", "published", "cancelled")
        created_by_email: Email of admin member creating the event
    """
    db = SessionLocal()
    try:
        # Get admin member
        admin = db.query(Member).filter(Member.email == created_by_email).first()
        if not admin:
            raise ValueError(f"Admin member with email {created_by_email} not found. Please create an admin member first.")
        
        # Validate status
        status_val = status.lower()
        if status_val not in ["draft", "published", "cancelled"]:
            status_val = "published"
        
        # Check if event with same title already exists
        existing = db.query(Event).filter(Event.title == title).first()
        if existing:
            print(f"Event '{title}' already exists. Skipping...")
            return existing
        
        # Create event
        event = Event(
            id=str(uuid.uuid4()),
            title=title,
            description=description,
            event_date=event_date,
            location=location,
            featured_image_url=featured_image_url,
            is_featured=is_featured,
            category=category,
            theme=theme,
            status=status_val,
            created_by=admin.id,
        )
        
        db.add(event)
        db.commit()
        db.refresh(event)
        
        print(f"✓ Successfully added event: {title}")
        print(f"  ID: {event.id}")
        print(f"  Date: {event.event_date}")
        print(f"  Status: {event.status}")
        
        return event
        
    except Exception as e:
        db.rollback()
        print(f"✗ Error adding event: {e}")
        raise
    finally:
        db.close()


def main():
    """Example usage - modify this function with your event details."""
    
    # Example events - replace with your actual event details
    events_to_add = [
        {
            "title": "Example Event 1",
            "description": "This is an example event description.",
            "event_date": datetime(2026, 3, 15, 14, 0, 0, tzinfo=timezone.utc),
            "location": "CEDAT Hub, Nairobi",
            "category": "Workshop",
            "theme": "Tech",
            "is_featured": True,
            "status": "published",
        },
        # Add more events here...
    ]
    
    print(f"Adding {len(events_to_add)} event(s)...")
    print("-" * 50)
    
    for event_data in events_to_add:
        try:
            add_event(**event_data)
        except Exception as e:
            print(f"Failed to add event: {e}")
            continue
    
    print("-" * 50)
    print("Done!")


if __name__ == "__main__":
    # If run directly, use main() which has example events
    # You can also import this module and call add_event() directly
    main()
