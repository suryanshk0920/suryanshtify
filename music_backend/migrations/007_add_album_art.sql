-- Migration 007: Add album_art column to songs table
-- Run this in Supabase SQL Editor

-- Add album_art column
ALTER TABLE songs 
ADD COLUMN IF NOT EXISTS album_art TEXT;

-- Set default album art for Sury's recordings
-- Replace with your actual Supabase storage URL
UPDATE songs 
SET album_art = 'https://your-project.supabase.co/storage/v1/object/public/album-art/sury-profile.jpg'
WHERE artist ILIKE '%sury%';

-- Verify
SELECT id, title, artist, album_art FROM songs LIMIT 5;
