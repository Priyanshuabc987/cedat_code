"""
Script to remove dummy events and add the new Startup Mixer event.
Usage: python scripts/update_events.py
Or via Docker: docker exec cedat-backend python scripts/update_events.py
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
from app.models.event import Event, EventImage, EventStatus

ADMIN_EMAIL = "admin@cedat.org"

# List of dummy/sample event titles to remove
DUMMY_EVENT_TITLES = [
    "Startup Pitch Night",
    "Tech Founders Meetup",
    "Investor Connect Workshop",
    "Sustainability & Green Tech Forum",
    "Product Design Sprint",
]

def remove_dummy_events():
    """Remove all dummy/sample events from the database."""
    db = SessionLocal()
    try:
        removed = 0
        for title in DUMMY_EVENT_TITLES:
            events = db.query(Event).filter(Event.title == title).all()
            for event in events:
                print(f"Removing dummy event: {title} (ID: {event.id})")
                db.delete(event)
                removed += 1
        
        db.commit()
        print(f"✓ Removed {removed} dummy event(s).")
        return removed
    except Exception as e:
        db.rollback()
        print(f"✗ Error removing dummy events: {e}")
        raise
    finally:
        db.close()


def add_startup_mixer_event():
    """Add the Startup Mixer by CEDAT event."""
    db = SessionLocal()
    try:
        # Get admin member
        admin = db.query(Member).filter(Member.email == ADMIN_EMAIL).first()
        if not admin:
            raise ValueError(f"Admin member with email {ADMIN_EMAIL} not found. Please create an admin member first.")
        
        # Check if event already exists
        existing = db.query(Event).filter(Event.title == "Startup Mixer by CEDAT").first()
        if existing:
            print(f"Event 'Startup Mixer by CEDAT' already exists. Updating...")
            # Update existing event
            existing.description = """A special event designed to connect Entrepreneurs, Professionals, Mentors, Enablers, Freelancers & Learners. This event offers a great opportunity to meet new people, exchange experiences, and find potential partners for your startup. It's a space where people from different fields come together to share ideas, learn new things, and build strong connections. Everyone is encouraged to step outside their usual routines, talk openly about their business & startup journey. Whether you're an entrepreneur with a big idea, a mentor with valuable advice, or an investor looking for new opportunities, this event made for you. What makes this event stand out is the chance for participants to step outside their comfort zones and openly talk about their experiences, challenges, and successes in the world of startups. Don't miss out the chance to connect with like-minded individuals and take your business or startup to the next level. It's a place where ideas grow and opportunities take shape. Let's connect, explore, network and grow together in a supportive and dynamic community.

For registration and more details, visit: https://luma.com/nb9s0qrq

If you have any queries, please feel free to reach out to us - 8971515241 / 6362850039"""
            existing.event_date = datetime(2026, 2, 19, 18, 0, 0, tzinfo=timezone.utc)  # Feb 19, 2026, 6:00 PM UTC
            existing.location = "Global Incubation Services, CA Site, 1, HAL 3rd Stage EXTN, behind Hotel Leela Palace, HAL 2nd Stage, Kodihalli, Bengaluru, Karnataka 560008, India"
            existing.featured_image_url = "s3://cedat-uploads-123/cedatevents/1st.jpeg"
            existing.category = "Networking"
            existing.theme = "Tech"
            existing.status = EventStatus.PUBLISHED.value
            existing.is_featured = True
            
            db.commit()
            db.refresh(existing)
            print(f"✓ Updated event: Startup Mixer by CEDAT")
            print(f"  ID: {existing.id}")
            return existing
        else:
            # Create new event
            event = Event(
                id=str(uuid.uuid4()),
                title="Startup Mixer by CEDAT",
                description="""A special event designed to connect Entrepreneurs, Professionals, Mentors, Enablers, Freelancers & Learners. This event offers a great opportunity to meet new people, exchange experiences, and find potential partners for your startup. It's a space where people from different fields come together to share ideas, learn new things, and build strong connections. Everyone is encouraged to step outside their usual routines, talk openly about their business & startup journey. Whether you're an entrepreneur with a big idea, a mentor with valuable advice, or an investor looking for new opportunities, this event made for you. What makes this event stand out is the chance for participants to step outside their comfort zones and openly talk about their experiences, challenges, and successes in the world of startups. Don't miss out the chance to connect with like-minded individuals and take your business or startup to the next level. It's a place where ideas grow and opportunities take shape. Let's connect, explore, network and grow together in a supportive and dynamic community.

For registration and more details, visit: https://luma.com/nb9s0qrq

If you have any queries, please feel free to reach out to us - 8971515241 / 6362850039""",
                event_date=datetime(2026, 2, 19, 18, 0, 0, tzinfo=timezone.utc),  # Feb 19, 2026, 6:00 PM UTC
                location="Global Incubation Services, CA Site, 1, HAL 3rd Stage EXTN, behind Hotel Leela Palace, HAL 2nd Stage, Kodihalli, Bengaluru, Karnataka 560008, India",
                featured_image_url="s3://cedat-uploads-123/cedatevents/1st.jpeg",
                is_featured=True,
                category="Networking",
                theme="Tech",
                status=EventStatus.PUBLISHED.value,
                created_by=admin.id,
            )
            
            db.add(event)
            db.commit()
            db.refresh(event)
            
            print(f"✓ Successfully added event: Startup Mixer by CEDAT")
            print(f"  ID: {event.id}")
            print(f"  Date: {event.event_date}")
            print(f"  Status: {event.status}")
            print(f"  Location: {event.location}")
            
            return event
        
    except Exception as e:
        db.rollback()
        print(f"✗ Error adding event: {e}")
        raise
    finally:
        db.close()


def main():
    """Main function to remove dummy events and add the new event."""
    print("=" * 60)
    print("Updating Events Database")
    print("=" * 60)
    print()
    
    # Step 1: Remove dummy events
    print("Step 1: Removing dummy events...")
    print("-" * 60)
    try:
        removed_count = remove_dummy_events()
        print()
    except Exception as e:
        print(f"Error: {e}")
        return
    
    # Step 2: Add new event
    print("Step 2: Adding Startup Mixer by CEDAT event...")
    print("-" * 60)
    try:
        add_startup_mixer_event()
        print()
    except Exception as e:
        print(f"Error: {e}")
        return
    
    # Summary
    print("=" * 60)
    print("Summary")
    print("=" * 60)
    db = SessionLocal()
    try:
        total_events = db.query(Event).count()
        published_events = db.query(Event).filter(Event.status == "published").count()
        print(f"Total events in database: {total_events}")
        print(f"Published events: {published_events}")
    finally:
        db.close()
    
    print()
    print("✓ Done!")


if __name__ == "__main__":
    main()
