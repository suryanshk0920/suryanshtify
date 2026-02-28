-- Migration: Add embedding support and caching tables

-- 1. Add embedding column to songs table
ALTER TABLE songs 
ADD COLUMN IF NOT EXISTS embedding FLOAT8[];

-- 2. Create index on embedding for faster similarity searches
CREATE INDEX IF NOT EXISTS idx_songs_embedding ON songs USING GIN(embedding);

-- 3. Create user_recommendations cache table
CREATE TABLE IF NOT EXISTS user_recommendations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id TEXT NOT NULL,
    recommendations JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id)
);

CREATE INDEX IF NOT EXISTS idx_user_recommendations_user_id ON user_recommendations(user_id);
CREATE INDEX IF NOT EXISTS idx_user_recommendations_created_at ON user_recommendations(created_at DESC);

-- 4. Add indexes for performance
CREATE INDEX IF NOT EXISTS idx_listening_history_user_song ON listening_history(user_id, song_id);
CREATE INDEX IF NOT EXISTS idx_listening_history_song_created ON listening_history(song_id, created_at DESC);

-- 5. Add completed index for faster queries
CREATE INDEX IF NOT EXISTS idx_listening_history_completed ON listening_history(completed) WHERE completed = true;

COMMENT ON COLUMN songs.embedding IS 'Audio feature embedding vector (27 dimensions: tempo, spectral_centroid, zcr, 13 MFCCs, 12 chroma)';
COMMENT ON TABLE user_recommendations IS 'Cached recommendations updated every 10 minutes';
