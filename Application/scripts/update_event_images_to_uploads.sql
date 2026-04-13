-- Update events and event_images to use uploaded images from uploads/events/
-- Backend serves /uploads from cedat_code/uploads; /uploads/events/<file> works.
-- Run: mysql -u root -p -h 127.0.0.1 cedat < scripts/update_event_images_to_uploads.sql

-- =============================================================================
-- 1. EVENT_IMAGES: replace image_url with /uploads/events/<your-uploaded-files>
-- =============================================================================
-- Mapping (user's list -> event_images): 6 rows, captions/display_order preserved

UPDATE event_images SET image_url = '/uploads/events/0addd43f-5e9b-48ab-adaa-b0ed40d732d7.jpg' WHERE id = 'image-001';
UPDATE event_images SET image_url = '/uploads/events/3a232ebc-2401-4ed9-94e7-d3b03f518bae.jpg' WHERE id = 'image-002';
UPDATE event_images SET image_url = '/uploads/events/3b016280-01a4-4f6d-8c0f-a6c395f60b81.jpg' WHERE id = 'image-003';
UPDATE event_images SET image_url = '/uploads/events/087b81b7-8c17-4d87-917d-faa63742f206.jpg' WHERE id = 'image-004';
UPDATE event_images SET image_url = '/uploads/events/c10dc49d-c2f0-4ed4-8479-eb895e4e200a.jpg' WHERE id = 'image-005';
UPDATE event_images SET image_url = '/uploads/events/cf450703-2d0b-42f2-b35f-582ce50390d9.jpg' WHERE id = 'image-006';

-- =============================================================================
-- 2. EVENTS: set featured_image_url to first gallery image per event (from uploads/events)
-- =============================================================================

UPDATE events SET featured_image_url = '/uploads/events/0addd43f-5e9b-48ab-adaa-b0ed40d732d7.jpg' WHERE id = 'event-001';
UPDATE events SET featured_image_url = '/uploads/events/3b016280-01a4-4f6d-8c0f-a6c395f60b81.jpg' WHERE id = 'event-002';
UPDATE events SET featured_image_url = '/uploads/events/087b81b7-8c17-4d87-917d-faa63742f206.jpg' WHERE id = 'event-003';
UPDATE events SET featured_image_url = '/uploads/events/c10dc49d-c2f0-4ed4-8479-eb895e4e200a.jpg' WHERE id = 'event-004';
UPDATE events SET featured_image_url = '/uploads/events/cf450703-2d0b-42f2-b35f-582ce50390d9.jpg' WHERE id = 'event-005';

-- =============================================================================
-- Verify (optional)
-- =============================================================================
-- SELECT id, event_id, image_url, caption, display_order FROM event_images ORDER BY event_id, display_order;
-- SELECT id, title, featured_image_url FROM events ORDER BY id;
