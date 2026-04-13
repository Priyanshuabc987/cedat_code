"""
Seed sample events and admin user for local/Docker development.
Run locally: python seed_sample_events.py (from backend dir)
Run in Docker: docker exec cedat-backend python /app/seed_sample_events.py
"""
import os
import sys
import uuid
from datetime import datetime, timezone, timedelta

# Support both local and Docker runs
_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _root)

from app.database import SessionLocal
from app.models.member import Member
from app.models.event import Event, EventStatus
from app.core.security import get_password_hash
from app.utils.slug import generate_profile_slug

ADMIN_EMAIL = "admin@cedat.org"
ADMIN_PASSWORD = "admin123"
ADMIN_ID = "aa88947d-0bb5-49ae-a334-b820c1c2afcf"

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
        "description": "Join us for an evening of innovation! Local startups will pitch their ideas to investors and the community.",
        "location": "CEDAT Hub, Nairobi",
        "category": "Networking",
        "theme": "Tech",
        "image_idx": 0,
        "days_from_now": 14,
    },
    {
        "title": "Tech Founders Meetup",
        "description": "Monthly meetup for tech founders to share experiences, challenges, and opportunities.",
        "location": "iHub, Ngong Road",
        "category": "Meetup",
        "theme": "Tech",
        "image_idx": 1,
        "days_from_now": 21,
    },
    {
        "title": "Investor Connect Workshop",
        "description": "Learn how to prepare for fundraising. Panel discussion with seasoned investors.",
        "location": "Nairobi Garage",
        "category": "Workshop",
        "theme": "Finance",
        "image_idx": 2,
        "days_from_now": 28,
    },
    {
        "title": "Sustainability & Green Tech Forum",
        "description": "Exploring sustainable business models and green technology innovations.",
        "location": "Strathmore University",
        "category": "Conference",
        "theme": "Sustainability",
        "image_idx": 3,
        "days_from_now": 35,
    },
    {
        "title": "Product Design Sprint",
        "description": "Hands-on product design workshop. Learn rapid prototyping and design thinking.",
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

        created = 0
        for ev in SAMPLE_EVENTS:
            existing = db.query(Event).filter(Event.title == ev["title"]).first()
            if existing:
                continue

            event_date = datetime.now(timezone.utc) + timedelta(days=ev["days_from_now"])
            img_name = SAMPLE_IMAGES[ev["image_idx"] % len(SAMPLE_IMAGES)]
            featured_url = f"/uploads/events/{img_name}"

            event = Event(
                id=str(uuid.uuid4()),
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
