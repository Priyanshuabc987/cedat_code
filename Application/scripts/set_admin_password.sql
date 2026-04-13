-- Set admin password to Admin@123 (pbkdf2_sha256 hash)
-- Run: mysql -u root -p cedat < scripts/set_admin_password.sql
-- Or paste into MySQL client.

-- Hash for "Admin@123" (passlib pbkdf2_sha256, same as app)
-- Generated with: CryptContext(schemes=["pbkdf2_sha256"]).hash("Admin@123")

-- Option 1: Update ALL admin users (is_admin = 1)
UPDATE members
SET password_hash = '$pbkdf2-sha256$29000$QmhtrVXq3dtbq5VyjvGecw$ruBRjKGA7McXsGsLUqckA5RZ9Nxk/ggHBGFsFOM9Ziw'
WHERE is_admin = 1;

-- Option 2: Update a specific admin by email (uncomment and set email)
-- UPDATE members
-- SET password_hash = '$pbkdf2-sha256$29000$QmhtrVXq3dtbq5VyjvGecw$ruBRjKGA7McXsGsLUqckA5RZ9Nxk/ggHBGFsFOM9Ziw'
-- WHERE email = 'admin@example.com' AND is_admin = 1;

-- Option 3: Update by member id (uncomment and set id)
-- UPDATE members
-- SET password_hash = '$pbkdf2-sha256$29000$QmhtrVXq3dtbq5VyjvGecw$ruBRjKGA7McXsGsLUqckA5RZ9Nxk/ggHBGFsFOM9Ziw'
-- WHERE id = 'aa88947d-0bb5-49ae-a334-b820c1c2afcf';

-- Verify (optional)
-- SELECT id, email, is_admin, LEFT(password_hash, 30) AS hash_preview FROM members WHERE is_admin = 1;
