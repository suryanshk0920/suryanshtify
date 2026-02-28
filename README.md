# Suryanshtify - Personal Music Streaming System

A complete, production-ready music streaming platform with AI-powered hybrid recommendations, built with Python (FastAPI), Flutter, and Supabase.

## 🎯 Project Overview

Suryanshtify is a full-stack music streaming system that automatically processes music files, extracts audio embeddings, generates intelligent recommendations, and provides a cross-platform mobile/web interface for seamless playback.

### Key Features

- **Automatic Music Ingestion**: Monitors folder for new MP3 files, converts to optimized AAC format
- **Hybrid AI Recommendations**: Combines behavior analysis (50%), content similarity (30%), and trending (20%)
- **Audio Embeddings**: 27-dimensional feature vectors using librosa (tempo, spectral features, MFCCs, chroma)
- **Cross-Platform Flutter App**: Works on Web, Android, and iOS
- **Preloading & Caching**: Spotify-like instant skip with smart preloading
- **Progressive Streaming**: Optimized AAC files with faststart flag for immediate playback
- **Real-time Analytics**: Tracks listening behavior for personalized recommendations

## 📁 Project Structure

```
suryanshtify/
├── music_uploader/          # Automatic music ingestion service
│   ├── watcher.py          # Monitors raw_music/ folder for new files
│   ├── processor.py        # Converts MP3 → AAC 96kbps, extracts metadata
│   ├── metadata.py         # Extracts title, artist, album, duration
│   ├── embedding_extractor.py  # Generates 27D audio embeddings
│   ├── supabase_client.py  # Uploads to Supabase Storage & DB
│   ├── raw_music/          # Drop MP3 files here
│   └── processed_music/    # Optimized AAC output
│
├── music_backend/          # FastAPI REST API
│   ├── main.py            # FastAPI app with CORS, scheduler
│   ├── config.py          # Environment configuration
│   ├── scheduler.py       # APScheduler for recommendation caching
│   ├── routes/
│   │   ├── songs.py       # GET /songs, /songs/{id} with streaming URLs
│   │   ├── recommendations.py  # GET /recommendations/{user_id}
│   │   └── listening_history.py  # POST listen events
│   ├── services/
│   │   ├── embedding_engine.py  # Cosine similarity for content-based
│   │   ├── behavior_engine.py   # Collaborative filtering
│   │   ├── hybrid_recommendation_engine.py  # Combines all signals
│   │   └── cache_service.py     # Precomputes recommendations
│   ├── models/
│   │   └── schemas.py     # Pydantic models
│   └── migrations/
│       └── 001_add_embeddings.sql  # Database schema updates
│
└── music_flutter_app/      # Flutter cross-platform app
    ├── lib/
    │   ├── main.dart      # App entry point
    │   ├── config/
    │   │   └── app_config.dart  # API URLs (localhost/ngrok)
    │   ├── models/
    │   │   └── song.dart  # Song, Recommendation models
    │   ├── providers/
    │   │   ├── music_provider.dart   # Song list, search, pagination
    │   │   └── player_provider.dart  # Audio playback, preloading, caching
    │   ├── services/
    │   │   └── api_service.dart  # HTTP client for backend API
    │   ├── screens/
    │   │   ├── home_screen.dart  # Main UI with tabs
    │   │   └── recommendations_screen.dart  # AI recommendations
    │   └── widgets/
    │       ├── song_list.dart    # Infinite scroll song list
    │       ├── player_bar.dart   # Bottom player controls
    │       └── player_sheet.dart # Full-screen player modal
    └── android/
        └── app/src/main/AndroidManifest.xml  # App name: Suryanshtify
```

## 🏗️ Architecture

### System Flow

```
1. User drops MP3 → raw_music/
2. Watcher detects → Processor converts to AAC 96kbps
3. Embedding extractor generates 27D feature vector
4. Upload to Supabase Storage (songs/{hash}.m4a)
5. Insert metadata + embedding into PostgreSQL
6. Backend generates recommendations every 10 minutes
7. Flutter app streams music with preloading
8. Listening history updates recommendations
```

### Technology Stack

**Backend:**
- FastAPI (Python 3.10+)
- Supabase (PostgreSQL + Storage)
- APScheduler (background tasks)
- librosa (audio analysis)
- ffmpeg (audio conversion)
- numpy, scikit-learn (ML)

**Frontend:**
- Flutter 3.0+
- Provider (state management)
- just_audio (audio playback)
- http (API client)

**Infrastructure:**
- Supabase Cloud (database + storage)
- ngrok (mobile testing tunnel)

## 🗄️ Database Schema

### `songs` Table
```sql
CREATE TABLE songs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title TEXT NOT NULL,
    artist TEXT NOT NULL,
    album TEXT,
    duration INTEGER NOT NULL,
    file_url TEXT NOT NULL,
    file_hash TEXT UNIQUE NOT NULL,
    embedding FLOAT8[] NULL,  -- 27-dimensional array
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_songs_embedding ON songs USING GIN(embedding);
CREATE INDEX idx_songs_created_at ON songs(created_at DESC);
```

### `listening_history` Table
```sql
CREATE TABLE listening_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id TEXT NOT NULL,
    song_id UUID REFERENCES songs(id),
    started_at TIMESTAMP NOT NULL,
    listened_seconds INTEGER DEFAULT 0,
    completed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_listening_user_song ON listening_history(user_id, song_id);
CREATE INDEX idx_listening_created_at ON listening_history(created_at DESC);
```

### `user_recommendations` Table (Cache)
```sql
CREATE TABLE user_recommendations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id TEXT NOT NULL,
    song_id UUID REFERENCES songs(id),
    score FLOAT NOT NULL,
    reason TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_recommendations_user ON user_recommendations(user_id, score DESC);
```

## 🚀 Setup Instructions

### Prerequisites

- Python 3.10+
- Flutter 3.0+
- ffmpeg installed and in PATH
- Supabase account
- ngrok (for mobile testing)

### 1. Music Uploader Setup

```bash
cd music_uploader

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your Supabase credentials:
# SUPABASE_URL=https://your-project.supabase.co
# SUPABASE_ANON_KEY=your-anon-key
# SUPABASE_SERVICE_KEY=your-service-key
# STORAGE_BUCKET_NAME=music

# Run the watcher
python watcher.py
```

**What it does:**
- Monitors `raw_music/` folder
- Converts MP3 → AAC 96kbps M4A
- Extracts 27D audio embeddings
- Uploads to Supabase Storage
- Inserts metadata into PostgreSQL

### 2. Backend API Setup

```bash
cd music_backend

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with:
# SUPABASE_URL=https://your-project.supabase.co
# SUPABASE_ANON_KEY=your-anon-key
# SUPABASE_SERVICE_KEY=your-service-key
# STORAGE_BUCKET_NAME=music
# CORS_ORIGINS=*

# Run migrations
# Execute migrations/001_add_embeddings.sql in Supabase SQL editor

# Start the server
python main.py
```

**API runs on:** `http://localhost:8000`

**Key Endpoints:**
- `GET /songs?page=1&page_size=20&query=search` - Paginated song list
- `GET /songs/{song_id}` - Song detail with streaming URL
- `GET /recommendations/{user_id}?limit=20` - AI recommendations
- `POST /listening-history/start` - Record listen start
- `POST /listening-history/complete` - Record listen completion

### 3. Flutter App Setup

```bash
cd music_flutter_app

# Install dependencies
flutter pub get

# Configure API URL
# Edit lib/config/app_config.dart:
# - For web: use http://localhost:8000
# - For mobile: use ngrok URL

# Run on web
flutter run -d chrome

# Run on Android
flutter run -d <device-id>

# Build APK
flutter build apk
```

### 4. Mobile Testing with ngrok

```bash
# Start ngrok tunnel
ngrok http 8000

# Copy the HTTPS URL (e.g., https://286a-136-233-152-171.ngrok-free.app)
# Update music_flutter_app/lib/config/app_config.dart:
# static const String _mobileApiUrl = 'https://your-ngrok-url.ngrok-free.app';
```

## 🎵 Audio Processing Details

### Conversion Pipeline

1. **Input**: MP3 files (any bitrate)
2. **Output**: AAC M4A @ 96kbps
3. **Optimization**: 
   - `-movflags +faststart` for progressive streaming
   - Album art resized to 300x300
   - Metadata stripped except essentials
4. **File Size**: ~1-2MB per song (3-4 minutes)

### Embedding Extraction (27 Dimensions)

```python
Features extracted:
- Tempo (1D)
- Spectral Centroid mean/std (2D)
- Spectral Rolloff mean/std (2D)
- Zero Crossing Rate mean/std (2D)
- MFCCs 1-13 mean (13D)
- Chroma mean (12D) - reduced to 7D via PCA
Total: 27 dimensions
```

## 🤖 Recommendation Algorithm

### Hybrid Scoring Formula

```
Final Score = (0.5 × Behavior Score) + (0.3 × Content Score) + (0.2 × Trending Score)
```

**1. Behavior Score (50%)**
- Collaborative filtering based on user listening history
- Finds similar users and recommends their favorites
- Weighted by completion rate and recency

**2. Content Score (30%)**
- Cosine similarity between song embeddings
- Recommends songs with similar audio features
- Uses user's top 10 most-played songs as seeds

**3. Trending Score (20%)**
- Recent popularity (last 7 days)
- Weighted by unique listeners and play count
- Prevents filter bubble

### Caching Strategy

- Recommendations precomputed every 10 minutes (APScheduler)
- Stored in `user_recommendations` table
- API serves from cache (instant response)
- Cache invalidated on new listening events

## 📱 Flutter App Features

### Audio Player

**Capabilities:**
- Progressive streaming (starts playing while downloading)
- Preloading next song in queue (Spotify-like instant skip)
- URL caching (50 songs in memory)
- Audio source caching (2 preloaded songs)
- Background playback support
- Seek, play, pause, next, previous controls

**State Management:**
- `PlayerProvider`: Audio playback, queue management
- `MusicProvider`: Song list, search, pagination

**UI Components:**
- Infinite scroll with shimmer loading
- Debounced search (500ms)
- Bottom player bar with progress
- Full-screen player modal
- Loading states for buffering

### Performance Optimizations

1. **Backend URL Caching**: Streaming URLs cached 50 minutes
2. **Frontend URL Caching**: 50 songs in memory
3. **Preloading**: Next song loaded while current plays
4. **Instant UI Updates**: Song name changes immediately on skip
5. **Progressive Streaming**: AAC with faststart flag

## 🔧 Configuration Files

### Backend `.env`
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-key
STORAGE_BUCKET_NAME=music
CORS_ORIGINS=*
```

### Uploader `.env`
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-key
STORAGE_BUCKET_NAME=music
```

### Flutter `app_config.dart`
```dart
class AppConfig {
  static const String _webApiUrl = 'http://localhost:8000';
  static const String _mobileApiUrl = 'https://your-ngrok-url.ngrok-free.app';
  static const String userId = 'user_001';
  
  static String get apiBaseUrl {
    return kIsWeb ? _webApiUrl : _mobileApiUrl;
  }
}
```

## 🐛 Troubleshooting

### Music Uploader Issues

**Problem**: "Invalid URL 'None/storage/v1/object'"
- **Solution**: Check `.env` file has correct `SUPABASE_URL`

**Problem**: Files not processing
- **Solution**: Ensure ffmpeg is installed: `ffmpeg -version`

**Problem**: Embedding extraction fails
- **Solution**: Install librosa: `pip install librosa soundfile`

### Backend Issues

**Problem**: CORS errors in browser
- **Solution**: Set `CORS_ORIGINS=*` in `.env`, restart backend

**Problem**: Slow song loading
- **Solution**: Backend caches URLs for 50 minutes, should be fast after first load

**Problem**: Recommendations empty
- **Solution**: Wait 10 minutes for scheduler to run, or restart backend

### Flutter Issues

**Problem**: Can't connect from physical device
- **Solution**: Use ngrok tunnel, update `app_config.dart` with ngrok URL

**Problem**: Audio won't play
- **Solution**: Check streaming URL in backend logs, verify Supabase Storage permissions

**Problem**: Preloading not working
- **Solution**: Check console logs for "Preloaded next song" messages

## 📊 Performance Metrics

- **Song Loading**: 1-2 seconds (first time), instant (cached)
- **Skip to Next**: Instant (preloaded)
- **Search**: <500ms (debounced)
- **Recommendations**: <100ms (cached)
- **Audio Conversion**: ~10 seconds per song
- **Embedding Extraction**: ~5 seconds per song

## 🔐 Security Notes

- Supabase Storage uses signed URLs (1 hour expiry)
- Backend caches URLs for 50 minutes
- CORS configured for development (`*`)
- For production: Set specific CORS origins
- Use Supabase RLS policies for multi-user

## 🚀 Future Enhancements

- [ ] Playlist creation and management
- [ ] Social features (share songs, follow users)
- [ ] Lyrics integration
- [ ] Offline mode with local caching
- [ ] Desktop app (Windows, macOS, Linux)
- [ ] Voice commands
- [ ] Equalizer and audio effects
- [ ] Podcast support
- [ ] Multi-language support

## 📝 Version History

### v2.0.0 (Current)
- Hybrid AI recommendations with embeddings
- Flutter cross-platform app
- Preloading and caching
- Instant skip functionality
- Solid UI with Material 3

### v1.0.0
- Basic music streaming
- Automatic ingestion
- Simple behavior-based recommendations
- Streamlit test UI (removed)

## 👨‍💻 Development Notes

### Adding New Songs
1. Drop MP3 files into `music_uploader/raw_music/`
2. Watcher automatically processes and uploads
3. Songs appear in app within 30 seconds

### Testing Recommendations
1. Play several songs completely
2. Wait 10 minutes for cache refresh
3. Check "For You" tab in app

### Debugging
- Backend logs: `music_backend/logs/music_api.log`
- Uploader logs: `music_uploader/logs/music_uploader.log`
- Flutter logs: Check console output

### Code Style
- Python: PEP 8, type hints
- Dart: Flutter style guide, null safety
- Comments: Explain "why", not "what"

## 📄 License

Personal project - All rights reserved

## 🙏 Acknowledgments

- librosa for audio analysis
- FastAPI for backend framework
- Flutter for cross-platform UI
- Supabase for backend infrastructure
- just_audio for Flutter audio playback

---

**Built with ❤️ for personal music streaming**
