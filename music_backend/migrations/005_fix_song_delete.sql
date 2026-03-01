-- Migration 005: Fix song deletion - Add RLS policies
-- Run this in Supabase SQL Editor

-- Enable RLS on songs table if not already enabled
ALTER TABLE songs ENABLE ROW LEVEL SECURITY;

-- Drop existing policies if any
DROP POLICY IF EXISTS "Anyone can read songs" ON songs;
DROP POLICY IF EXISTS "Service role can do anything" ON songs;

-- Allow everyone to read songs
CREATE POLICY "Anyone can read songs"
  ON songs FOR SELECT
  USING (true);

-- Allow service role (backend) to do everything
CREATE POLICY "Service role can do anything"
  ON songs
  TO service_role
  USING (true)
  WITH CHECK (true);

-- Verify policies
SELECT schemaname, tablename, policyname, permissive, roles, cmd, qual 
FROM pg_policies 
WHERE tablename = 'songs';
