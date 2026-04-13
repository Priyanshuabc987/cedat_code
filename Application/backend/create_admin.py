"""
One-off script to create an admin user.
Usage: python create_admin.py
Run from backend directory with venv activated.
"""
import os
import sys
import uuid

_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _root)

from app.database import SessionLocal
from app.models.member import Member
from app.core.security import get_password_hash
from app.utils.slug import generate_profile_slug

ADMIN_EMAIL = "shamanth.cedat@gmail.com"
ADMIN_PASSWORD = "Cedat@2026"


def main():
    db = SessionLocal()
    try:
        existing = db.query(Member).filter(Member.email == ADMIN_EMAIL).first()
        if existing:
            existing.password_hash = get_password_hash(ADMIN_PASSWORD)
            existing.is_admin = True
            db.commit()
            db.refresh(existing)
            print(f"Updated existing user to admin: {ADMIN_EMAIL}")
        else:
            existing_slugs = [m.profile_slug for m in db.query(Member.profile_slug).all()]
            profile_slug = generate_profile_slug("Shamanth Admin", existing_slugs)
            admin = Member(
                id=str(uuid.uuid4()),
                email=ADMIN_EMAIL,
                password_hash=get_password_hash(ADMIN_PASSWORD),
                full_name="Shamanth Admin",
                linkedin_url="https://linkedin.com/in/shamanth-admin",
                community_role="Ecosystem Enabler",
                functional_role="Other",
                company_name="CEDAT",
                designation="Admin",
                terms_accepted=True,
                is_admin=True,
                profile_slug=profile_slug,
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)
            print(f"Created admin: {ADMIN_EMAIL} / (password as provided)")
        print("Done.")
    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
