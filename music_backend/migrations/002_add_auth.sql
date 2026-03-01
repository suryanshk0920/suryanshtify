-- Migration 002: Add Authentication and User Management
-- Run this in Supabase SQL Editor

-- 1. Create user_profiles table
CREATE TABLE IF NOT EXISTS user_profiles (
  id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  email TEXT NOT NULL,
  display_name TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'listener' CHECK (role IN ('admin', 'listener')),
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 2. Add uploaded_by column to songs table
ALTER TABLE songs ADD COLUMN IF NOT EXISTS uploaded_by UUID REFERENCES auth.users(id);

-- 3. Add user_id column to listening_history table (if it exists)
DO $$ 
BEGIN
  IF EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'listening_history') THEN
    ALTER TABLE listening_history ADD COLUMN IF NOT EXISTS user_id UUID REFERENCES auth.users(id);
  END IF;
END $$;

-- 4. Create index for performance
CREATE INDEX IF NOT EXISTS idx_songs_uploaded_by ON songs(uploaded_by);
DO $$ 
BEGIN
  IF EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'listening_history') THEN
    CREATE INDEX IF NOT EXISTS idx_listening_history_user_id ON listening_history(user_id);
  END IF;
END $$;
CREATE INDEX IF NOT EXISTS idx_user_profiles_role ON user_profiles(role);

-- 5. Enable Row Level Security (RLS)
ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY;

-- 6. RLS Policies for user_profiles (simplified to avoid recursion)
-- Drop existing policies if any
DROP POLICY IF EXISTS "Users can read own profile" ON user_profiles;
DROP POLICY IF EXISTS "Users can update own profile" ON user_profiles;
DROP POLICY IF EXISTS "Admin can read all profiles" ON user_profiles;

-- Allow users to read their own profile
CREATE POLICY "Users can read own profile"
  ON user_profiles FOR SELECT
  USING (auth.uid() = id);

-- Allow users to update their own profile
CREATE POLICY "Users can update own profile"
  ON user_profiles FOR UPDATE
  USING (auth.uid() = id);

-- Allow service role to read all profiles (for backend queries)
-- This uses the service key, not user tokens, so no recursion
CREATE POLICY "Service role can read all profiles"
  ON user_profiles FOR SELECT
  TO service_role
  USING (true);

-- 7. Function to auto-create user profile on signup
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
  INSERT INTO public.user_profiles (id, email, display_name, role)
  VALUES (
    NEW.id,
    NEW.email,
    COALESCE(NEW.raw_user_meta_data->>'display_name', split_part(NEW.email, '@', 1)),
    COALESCE(NEW.raw_user_meta_data->>'role', 'listener')
  );
  RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 8. Trigger to create profile on user signup
DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
CREATE TRIGGER on_auth_user_created
  AFTER INSERT ON auth.users
  FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();

-- 9. Update existing songs to have a default admin user (run after creating admin user)
-- UPDATE songs SET uploaded_by = '<your-admin-user-id>' WHERE uploaded_by IS NULL;

-- 10. Update existing listening_history to use a default user (optional, if table exists)
-- UPDATE listening_history SET user_id = '<default-user-id>' WHERE user_id IS NULL;

COMMENT ON TABLE user_profiles IS 'User profile information linked to Supabase Auth';
COMMENT ON COLUMN user_profiles.role IS 'User role: admin (can upload) or listener (can only listen)';
