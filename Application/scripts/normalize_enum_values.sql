-- Normalize community_role and functional_role from enum NAMES (STUDENT, TECH)
-- to enum VALUES (Student, Tech) so they match the app's CommunityRole/FunctionalRole.
--
-- Run in MySQL Workbench or: mysql -u root -p cedat < scripts/normalize_enum_values.sql
--
-- If you get Error 1175 (safe update mode): this script turns it off for the session.

SET SQL_SAFE_UPDATES = 0;

-- community_role: name -> value
UPDATE members SET community_role = 'Student'           WHERE community_role = 'STUDENT';
UPDATE members SET community_role = 'Investor'          WHERE community_role = 'INVESTOR';
UPDATE members SET community_role = 'Startup Founder'   WHERE community_role = 'STARTUP_FOUNDER';
UPDATE members SET community_role = 'Institution'       WHERE community_role = 'INSTITUTION';
UPDATE members SET community_role = 'Government'        WHERE community_role = 'GOVERNMENT';
UPDATE members SET community_role = 'Ecosystem Enabler' WHERE community_role = 'ECOSYSTEM_ENABLER';
UPDATE members SET community_role = 'Aspiring Entrepreneur' WHERE community_role = 'ASPIRING_ENTREPRENEUR';

-- functional_role: name -> value
UPDATE members SET functional_role = 'Tech'       WHERE functional_role = 'TECH';
UPDATE members SET functional_role = 'Marketing'  WHERE functional_role = 'MARKETING';
UPDATE members SET functional_role = 'Sales'      WHERE functional_role = 'SALES';
UPDATE members SET functional_role = 'Operations' WHERE functional_role = 'OPERATIONS';
UPDATE members SET functional_role = 'Product'    WHERE functional_role = 'PRODUCT';
UPDATE members SET functional_role = 'Strategy'   WHERE functional_role = 'STRATEGY';
UPDATE members SET functional_role = 'Legal'      WHERE functional_role = 'LEGAL';
UPDATE members SET functional_role = 'Finance'    WHERE functional_role = 'FINANCE';
UPDATE members SET functional_role = 'Research'   WHERE functional_role = 'RESEARCH';
UPDATE members SET functional_role = 'Other'      WHERE functional_role = 'OTHER';

-- attendance_status (event_registrations): name -> value
UPDATE event_registrations SET attendance_status = 'registered' WHERE attendance_status = 'REGISTERED';
UPDATE event_registrations SET attendance_status = 'attended'   WHERE attendance_status = 'ATTENDED';
UPDATE event_registrations SET attendance_status = 'cancelled'  WHERE attendance_status = 'CANCELLED';

SET SQL_SAFE_UPDATES = 1;

-- Verify (optional)
-- SELECT community_role, functional_role, COUNT(*) FROM members GROUP BY 1, 2;
