-- Migration 004: Link existing songs to admin account
-- Run this in Supabase SQL Editor

-- Update all songs without uploaded_by to link to admin
-- Replace <your-admin-user-id> with your actual admin user ID

-- First, find your admin user ID:
-- SELECT id FROM user_profiles WHERE role = 'admin';

-- Then run this (replace the UUID):
UPDATE songs 
SET uploaded_by = (SELECT id FROM user_profiles WHERE role = 'admin' LIMIT 1)
WHERE uploaded_by IS NULL;

-- Verify the update
SELECT COUNT(*) as total_songs, 
       COUNT(uploaded_by) as songs_with_owner 
FROM songs;
