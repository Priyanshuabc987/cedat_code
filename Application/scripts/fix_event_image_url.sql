-- Fix the image URL for the Startup Mixer event
-- Change from s3:// URI format to HTTPS URL format

UPDATE events 
SET featured_image_url = 'https://cedat-uploads-123.s3.ap-south-1.amazonaws.com/cedatevents/1st.jpeg'
WHERE title = 'Startup Mixer by CEDAT' 
  AND (featured_image_url LIKE 's3://%' OR featured_image_url IS NULL);
