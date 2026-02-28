# Personal Music Streaming API

Production-ready REST API for music streaming with behavior-based recommendations.

## Features

- 🎵 Song metadata API with pagination & search
- 🔐 Signed URL streaming (direct from Supabase Storage)
- 📊 Listening behavior tracking
- 🎯 Behavior-based recommendation engine
- 📝 Structured logging with rotation
- 🚀 FastAPI with automatic OpenAPI docs
- 🔒 CORS configuration & input validation

## Tech Stack

- FastAPI
- Supabase PostgreSQL
- Supabase Storage
- Pydantic for validation

## Installation

1. Install dependencies:
```bash
cd music_backend
pip install -r requirements.txt
```

2. Configure environment:
```bash
cp .env.example .env
# Edit .env with your Supabase credentials
```

3. Create database table:
```sql
CREATE TABLE listening_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id TEXT NOT NULL,
    song_id UUID NOT NULL REFERENCES songs(id),
    listened_seconds INTEGER NOT NULL,
    completed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_user_id ON listening_history(user_id);
CREATE INDEX idx_song_id ON listening_history(song_id);
CREATE INDEX idx_created_at ON listening_history(created_at DESC);
```

## Running the API

Development mode:
```bash
python main.py
```

Production mode with uvicorn:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

API will be available at: http://localhost:8000

## API Documentation

Interactive docs: http://localhost:8000/docs
ReDoc: http://localhost:8000/redoc

## API Endpoints

### Songs

**GET /songs**
- Get paginated list of songs
- Query params: `page`, `page_size`, `query` (search)
- Returns: List of songs with metadata

```bash
curl "http://localhost:8000/songs?page=1&page_size=20"
curl "http://localhost:8000/songs?query=artist_name"
```

**GET /songs/{id}**
- Get detailed song metadata
- Returns: Song details + signed streaming URL (30 min expiration)

```bash
curl "http://localhost:8000/songs/{song_id}"
```

### Listening Tracking

**POST /listen/start**
- Record when user starts listening
- Body: `{"user_id": "user123", "song_id": "uuid", "started_at": "2024-01-01T00:00:00Z"}`

```bash
curl -X POST "http://localhost:8000/listen/start" \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user123", "song_id": "song-uuid", "started_at": "2024-01-01T00:00:00Z"}'
```

**POST /listen/complete**
- Record listening completion
- Body: `{"user_id": "user123", "song_id": "uuid", "listened_seconds": 180, "completed": true}`

```bash
curl -X POST "http://localhost:8000/listen/complete" \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user123", "song_id": "song-uuid", "listened_seconds": 180, "completed": true}'
```

### Recommendations

**GET /recommendations/{user_id}**
- Get personalized recommendations
- Query params: `limit` (default: 10, max: 50)
- Returns: Scored song recommendations

```bash
curl "http://localhost:8000/recommendations/user123?limit=10"
```

## Recommendation Algorithm

Behavior-based scoring:
- **Play count**: +1 per play
- **Completed listen**: +3 (>80% of duration)
- **Early skip**: -2 (<20 seconds)

Formula: `score = (plays × 1) + (completed × 3) - (early_skips × 2)`

Filters:
- Excludes recently played songs (last 20)
- Returns highest scoring songs
- Fallback to popular songs for new users

## Streaming Architecture

The API does NOT proxy audio files. Instead:

1. Client requests song details: `GET /songs/{id}`
2. API generates signed Supabase Storage URL (30 min expiration)
3. Client streams directly from Supabase Storage
4. Reduces backend load & improves performance

## Project Structure

```
music_backend/
├── main.py                          # FastAPI app entry point
├── config.py                        # Configuration management
├── logger.py                        # Logging setup
├── requirements.txt                 # Python dependencies
├── .env.example                     # Environment template
├── routes/
│   ├── songs.py                     # Song endpoints
│   ├── listening.py                 # Listening tracking
│   └── recommendations.py           # Recommendation endpoint
├── services/
│   ├── supabase_service.py          # Supabase integration
│   └── recommendation_engine.py     # Recommendation logic
├── models/
│   └── schemas.py                   # Pydantic models
└── logs/
    └── music_api.log                # Application logs
```

## Security Features

- Input validation with Pydantic
- SQL injection prevention (parameterized queries)
- CORS configuration
- Signed URLs with expiration
- Service key protection

## Performance Optimizations

- Indexed database queries
- Pagination (default: 20 items)
- Efficient aggregation queries
- No N+1 query problems
- Direct storage streaming

## Logging

Logs stored in `logs/music_api.log`:
- API requests
- Errors & exceptions
- Recommendation generation
- Rotating file handler (10MB max, 5 backups)

## Future Enhancements (Phase 3)

- JWT authentication
- Rate limiting
- AI-based similarity engine
- Collaborative filtering
- Audio feature extraction
- Advanced caching

## Troubleshooting

**Port already in use:**
```bash
# Change port in .env
API_PORT=8001
```

**CORS errors:**
```bash
# Add your frontend URL to .env
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

**Supabase connection errors:**
- Verify credentials in `.env`
- Check service key permissions
- Ensure tables exist

## License

MIT
