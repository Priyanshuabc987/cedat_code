-- Add two columns to members for sign-up questions (100–200 words each):
--   1. "Is there anything else you would like us to know about your experiences, interests & skills"
--   2. "What kind of support or resources do you need for your startup"
--
-- Run: mysql -u root -p -h 127.0.0.1 cedat < scripts/add_member_questions.sql
-- Or paste into MySQL Workbench. If you get "Duplicate column name", that column already exists.

-- 1. Experiences, interests & skills (100–200 words)
ALTER TABLE members ADD COLUMN experiences_interests_skills TEXT NULL;

-- 2. Startup support / resources needed (100–200 words)
ALTER TABLE members ADD COLUMN startup_support_needs TEXT NULL;
