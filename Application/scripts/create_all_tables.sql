-- CEDAT Database - Create All Tables
-- Run in order (foreign key dependencies)
-- Database: cedat (MySQL)

-- ============================================================================
-- 1. members
-- ============================================================================
CREATE TABLE members (
    id CHAR(36) NOT NULL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    linkedin_url VARCHAR(500) NOT NULL,
    community_role ENUM('Investor', 'Startup Founder', 'Institution', 'Government', 'Ecosystem Enabler', 'Aspiring Entrepreneur', 'Student') NOT NULL,
    functional_role ENUM('Tech', 'Marketing', 'Sales', 'Operations', 'Product', 'Strategy', 'Legal', 'Finance', 'Research', 'Other') NOT NULL,
    company_name VARCHAR(255) NOT NULL,
    designation VARCHAR(255) NOT NULL,
    phone VARCHAR(20) NULL,
    about_company VARCHAR(2000) NULL,
    building_description VARCHAR(2000) NULL,
    experiences_interests_skills TEXT NULL,
    startup_support_needs TEXT NULL,
    terms_accepted TINYINT(1) NOT NULL DEFAULT 0,
    is_admin TINYINT(1) NOT NULL DEFAULT 0,
    profile_slug VARCHAR(255) NOT NULL UNIQUE,
    profile_photo_url VARCHAR(500) NULL,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    INDEX idx_members_email (email),
    INDEX idx_members_profile_slug (profile_slug)
);

-- ============================================================================
-- 2. events
-- ============================================================================
CREATE TABLE events (
    id CHAR(36) NOT NULL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT NULL,
    event_date DATETIME(6) NOT NULL,
    location VARCHAR(255) NULL,
    featured_image_url VARCHAR(500) NULL,
    is_featured TINYINT(1) NOT NULL DEFAULT 0,
    category VARCHAR(100) NULL,
    theme VARCHAR(100) NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'draft',
    created_by CHAR(36) NOT NULL,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    INDEX idx_events_id (id),
    FOREIGN KEY (created_by) REFERENCES members(id)
);

-- ============================================================================
-- 3. event_images
-- ============================================================================
CREATE TABLE event_images (
    id CHAR(36) NOT NULL PRIMARY KEY,
    event_id CHAR(36) NOT NULL,
    image_url VARCHAR(500) NOT NULL,
    caption VARCHAR(500) NULL,
    display_order INT NOT NULL DEFAULT 0,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    INDEX idx_event_images_id (id),
    FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE
);

-- ============================================================================
-- 4. event_registrations
-- ============================================================================
CREATE TABLE event_registrations (
    id CHAR(36) NOT NULL PRIMARY KEY,
    event_id CHAR(36) NOT NULL,
    member_id CHAR(36) NOT NULL,
    qr_code VARCHAR(255) NULL UNIQUE,
    qr_code_image_url VARCHAR(500) NULL,
    registration_date DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    attendance_status ENUM('registered', 'attended', 'cancelled', 'pending_approval') NOT NULL DEFAULT 'registered',
    checked_in_at DATETIME(6) NULL,
    member_role VARCHAR(255) NULL,
    registration_metadata JSON NULL,
    qr_scanned_at DATETIME(6) NULL,
    scan_count INT NOT NULL DEFAULT 0,
    event_badge VARCHAR(100) NULL,
    INDEX idx_event_registrations_id (id),
    INDEX idx_event_registrations_qr_code (qr_code),
    FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
    FOREIGN KEY (member_id) REFERENCES members(id)
);
