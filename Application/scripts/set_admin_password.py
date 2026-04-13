"""
Set admin password to Admin@123.
Run from cedat_code/Gallery:  python scripts/set_admin_password.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models.member import Member
from app.core.security import get_password_hash

ADMIN_ID = "aa88947d-0bb5-49ae-a334-b820c1c2afcf"
NEW_PASSWORD = "Admin@123"


def main():
    db = SessionLocal()
    try:
        member = db.query(Member).filter(Member.id == ADMIN_ID).first()
        if not member:
            print(f"Admin not found: id={ADMIN_ID}")
            sys.exit(1)
        member.password_hash = get_password_hash(NEW_PASSWORD)
        db.commit()
        print(f"Password updated for {member.email}. New password: {NEW_PASSWORD}")
    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
