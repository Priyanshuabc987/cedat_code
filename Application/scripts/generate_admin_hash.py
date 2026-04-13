"""
Generate pbkdf2_sha256 hash for Admin@123 (same as app's passlib).
Use this if you need a fresh hash for set_admin_password.sql.

Run from Gallery:  python scripts/generate_admin_hash.py
"""
from passlib.context import CryptContext

# Must match app/core/security.py
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

PASSWORD = "Admin@123"
HASH = pwd_context.hash(PASSWORD)

def main():
    print("Password:", PASSWORD)
    print("Hash (pbkdf2_sha256):")
    print(HASH)
    print()
    print("-- MySQL: update all admins")
    # Escape single quotes in hash for SQL
    sql_hash = HASH.replace("'", "''")
    print(f"UPDATE members SET password_hash = '{sql_hash}' WHERE is_admin = 1;")

if __name__ == "__main__":
    main()
