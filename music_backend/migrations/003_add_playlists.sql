-- Migration 003: Add Playlist System
-- Run this in Supabase SQL Editor

-- 1. Create playlists table
CREATE TABLE IF NOT EXISTS playlists (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL,
  description TEXT,
  owner_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
  is_system BOOLEAN DEFAULT false,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 2. Create playlist_songs junction table
CREATE TABLE IF NOT EXISTS playlist_songs (
  playlist_id UUID REFERENCES playlists(id) ON DELETE CASCADE,
  song_id UUID REFERENCES songs(id) ON DELETE CASCADE,
  position INTEGER NOT NULL DEFAULT 0,
  added_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  PRIMARY KEY (playlist_id, song_id)
);

-- 3. Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_playlists_owner_id ON playlists(owner_id);
CREATE INDEX IF NOT EXISTS idx_playlists_is_system ON playlists(is_system);
CREATE INDEX IF NOT EXISTS idx_playlist_songs_playlist_id ON playlist_songs(playlist_id);
CREATE INDEX IF NOT EXISTS idx_playlist_songs_song_id ON playlist_songs(song_id);
CREATE INDEX IF NOT EXISTS idx_playlist_songs_position ON playlist_songs(playlist_id, position);

-- 4. Enable RLS
ALTER TABLE playlists ENABLE ROW LEVEL SECURITY;
ALTER TABLE playlist_songs ENABLE ROW LEVEL SECURITY;

-- 5. RLS Policies for playlists
-- Everyone can read playlists
CREATE POLICY "Anyone can read playlists"
  ON playlists FOR SELECT
  USING (true);

-- Users can create their own playlists
CREATE POLICY "Users can create own playlists"
  ON playlists FOR INSERT
  WITH CHECK (auth.uid() = owner_id);

-- Users can update their own playlists
CREATE POLICY "Users can update own playlists"
  ON playlists FOR UPDATE
  USING (auth.uid() = owner_id);

-- Users can delete their own playlists (except system playlists)
CREATE POLICY "Users can delete own playlists"
  ON playlists FOR DELETE
  USING (auth.uid() = owner_id AND is_system = false);

-- 6. RLS Policies for playlist_songs
-- Everyone can read playlist songs
CREATE POLICY "Anyone can read playlist songs"
  ON playlist_songs FOR SELECT
  USING (true);

-- Playlist owners can add songs
CREATE POLICY "Owners can add songs to playlists"
  ON playlist_songs FOR INSERT
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM playlists
      WHERE id = playlist_id AND owner_id = auth.uid()
    )
  );

-- Playlist owners can remove songs
CREATE POLICY "Owners can remove songs from playlists"
  ON playlist_songs FOR DELETE
  USING (
    EXISTS (
      SELECT 1 FROM playlists
      WHERE id = playlist_id AND owner_id = auth.uid()
    )
  );

-- 7. Function to auto-create system playlists for admin users
CREATE OR REPLACE FUNCTION create_admin_playlists()
RETURNS TRIGGER AS $$
BEGIN
  -- Only create playlists for admin users
  IF NEW.role = 'admin' THEN
    -- Create "Sury's Recordings" playlist (public)
    INSERT INTO playlists (name, description, owner_id, is_system)
    VALUES (
      'Sury''s Recordings',
      'Original recordings by Sury',
      NEW.id,
      true
    );
    
    -- Create "All Songs" playlist (public)
    INSERT INTO playlists (name, description, owner_id, is_system)
    VALUES (
      'All Songs',
      'All available songs',
      NEW.id,
      true
    );
  END IF;
  
  RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 8. Trigger to create playlists when admin user is created
DROP TRIGGER IF EXISTS on_admin_user_created ON user_profiles;
CREATE TRIGGER on_admin_user_created
  AFTER INSERT ON user_profiles
  FOR EACH ROW
  WHEN (NEW.role = 'admin')
  EXECUTE FUNCTION create_admin_playlists();

-- 9. Create playlists for existing admin users
DO $$
DECLARE
  admin_user RECORD;
BEGIN
  FOR admin_user IN SELECT id FROM user_profiles WHERE role = 'admin'
  LOOP
    -- Check if playlists already exist
    IF NOT EXISTS (SELECT 1 FROM playlists WHERE owner_id = admin_user.id AND name = 'Sury''s Recordings') THEN
      INSERT INTO playlists (name, description, owner_id, is_system)
      VALUES (
        'Sury''s Recordings',
        'Original recordings by Sury',
        admin_user.id,
        true
      );
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM playlists WHERE owner_id = admin_user.id AND name = 'All Songs') THEN
      INSERT INTO playlists (name, description, owner_id, is_system)
      VALUES (
        'All Songs',
        'All available songs',
        admin_user.id,
        true
      );
    END IF;
  END LOOP;
END $$;

COMMENT ON TABLE playlists IS 'User playlists and system playlists';
COMMENT ON TABLE playlist_songs IS 'Songs in playlists with ordering';
COMMENT ON COLUMN playlists.is_system IS 'System playlists cannot be deleted by users';
