-- Migration 006: Update listening_history to track authenticated users
-- Run this in Supabase SQL Editor

-- Add user_id column if it doesn't exist
ALTER TABLE listening_history 
ADD COLUMN IF NOT EXISTS user_id UUID REFERENCES auth.users(id);

-- Create index for performance
CREATE INDEX IF NOT EXISTS idx_listening_history_user_id ON listening_history(user_id);

-- Update existing records to use a default user (optional)
-- This links old listening history to the admin account
UPDATE listening_history 
SET user_id = (SELECT id FROM user_profiles WHERE role = 'admin' LIMIT 1)
WHERE user_id IS NULL;

-- Verify
SELECT COUNT(*) as total_records, 
       COUNT(user_id) as records_with_user 
FROM listening_history;
