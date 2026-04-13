"""
Seed sample events and admin user for local/Docker development.
Run: docker exec cedat-backend python -c "
import sys; sys.path.insert(0, '/app');
exec(open('/app/scripts/seed_sample_events.py').read().replace('if __name__', 'if False and __name__'));
main()
"
Or copy to backend and: python scripts/seed_sample_events.py
"""
import os
import sys
import uuid
from datetime import datetime, timezone

# Ensure app is importable (when run from /app in container)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if os.path.exists(os.path.join(os.path.dirname(__file__), '..', 'backend')):
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.database import SessionLocal
from app.models.member import Member
from app.models.event import Event, EventImage, EventStatus
from app.core.security import get_password_hash
from app.utils.slug import generate_profile_slug

ADMIN_EMAIL = "admin@cedat.org"
ADMIN_PASSWORD = "admin123"
ADMIN_ID = "aa88947d-0bb5-49ae-a334-b820c1c2afcf"

# Sample event images from uploads/events (use UUIDs that exist in container after docker cp)
SAMPLE_IMAGES = [
    "087b81b7-8c17-4d87-917d-faa63742f206.jpg",
    "0addd43f-5e9b-48ab-adaa-b0ed40d732d7.jpg",
    "0e1fa7f9-75d9-49bb-a5df-8e935cee889f.jpeg",
    "29265136-2347-41a2-8f91-5ad97df00050.jpeg",
    "3a232ebc-2401-4ed9-94e7-d3b03f518bae.jpg",
]

SAMPLE_EVENTS = [
    {
        "title": "Startup Pitch Night",
        "description": "Join us for an evening of innovation! Local startups will pitch their ideas to investors and the community. Network with founders, mentors, and fellow entrepreneurs.",
        "location": "CEDAT Hub, Nairobi",
        "category": "Networking",
        "theme": "Tech",
        "image_idx": 0,
        "days_from_now": 14,
    },
    {
        "title": "Tech Founders Meetup",
        "description": "Monthly meetup for tech founders to share experiences, challenges, and opportunities. Informal networking and knowledge exchange.",
        "location": "iHub, Ngong Road",
        "category": "Meetup",
        "theme": "Tech",
        "image_idx": 1,
        "days_from_now": 21,
    },
    {
        "title": "Investor Connect Workshop",
        "description": "Learn how to prepare for fundraising. Panel discussion with seasoned investors and a workshop on crafting the perfect pitch deck.",
        "location": "Nairobi Garage",
        "category": "Workshop",
        "theme": "Finance",
        "image_idx": 2,
        "days_from_now": 28,
    },
    {
        "title": "Sustainability & Green Tech Forum",
        "description": "Exploring sustainable business models and green technology innovations. Connect with impact-driven entrepreneurs and investors.",
        "location": "Strathmore University",
        "category": "Conference",
        "theme": "Sustainability",
        "image_idx": 3,
        "days_from_now": 35,
    },
    {
        "title": "Product Design Sprint",
        "description": "Hands-on product design workshop. Learn rapid prototyping, user research, and design thinking methodologies from industry experts.",
        "location": "CEDAT Innovation Lab",
        "category": "Workshop",
        "theme": "Tech",
        "image_idx": 4,
        "days_from_now": 42,
    },
]


def main():
    db = SessionLocal()
    try:
        # Ensure admin member exists
        admin = db.query(Member).filter(Member.email == ADMIN_EMAIL).first()
        if not admin:
            admin = Member(
                id=ADMIN_ID,
                email=ADMIN_EMAIL,
                password_hash=get_password_hash(ADMIN_PASSWORD),
                full_name="CEDAT Admin",
                linkedin_url="https://linkedin.com/in/cedat-admin",
                community_role="Ecosystem Enabler",
                functional_role="Other",
                company_name="CEDAT",
                designation="Community Manager",
                terms_accepted=True,
                is_admin=True,
                profile_slug=generate_profile_slug("CEDAT Admin", []),
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)
            print(f"Created admin: {ADMIN_EMAIL} / {ADMIN_PASSWORD}")
        else:
            print(f"Admin exists: {ADMIN_EMAIL}")

        # Create sample events
        created = 0
        for ev in SAMPLE_EVENTS:
            event_id = str(uuid.uuid4())
            event_date = datetime.now(timezone.utc)
            from datetime import timedelta
            event_date = event_date + timedelta(days=ev["days_from_now"])
            img_name = SAMPLE_IMAGES[ev["image_idx"] % len(SAMPLE_IMAGES)]
            featured_url = f"/uploads/events/{img_name}"

            existing = db.query(Event).filter(Event.title == ev["title"]).first()
            if existing:
                continue

            event = Event(
                id=event_id,
                title=ev["title"],
                description=ev["description"],
                event_date=event_date,
                location=ev["location"],
                featured_image_url=featured_url,
                is_featured=(ev["days_from_now"] <= 21),
                category=ev["category"],
                theme=ev["theme"],
                status=EventStatus.PUBLISHED.value,
                created_by=admin.id,
            )
            db.add(event)
            created += 1

        db.commit()
        print(f"Created {created} sample events.")
        total = db.query(Event).filter(Event.status == "published").count()
        print(f"Total published events: {total}")
    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
