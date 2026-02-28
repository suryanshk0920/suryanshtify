# Personal Music Ingestion System

Automatically detect, optimize, and upload MP3 files to Supabase with metadata extraction and deduplication.

## Features

- 🎵 Automatic MP3 file detection using watchdog
- 🔄 Audio optimization (MP3 → AAC at 96kbps)
- 🖼️ Album art extraction and resizing (300x300)
- 📊 Metadata extraction (title, artist, album, duration)
- 🔒 SHA256-based deduplication
- ☁️ Supabase Storage integration
- 💾 PostgreSQL metadata storage
- 🔁 Retry logic for failed uploads
- 📝 Structured logging with rotation

## Prerequisites

- Python 3.8+
- FFmpeg installed and in PATH
- Supabase account with:
  - Storage bucket named "music" (public or private)
  - PostgreSQL table "songs" (see schema below)

## Installation

1. Clone or download this project

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Install FFmpeg:
   - **Windows**: Download from https://ffmpeg.org/download.html
   - **macOS**: `brew install ffmpeg`
   - **Linux**: `sudo apt install ffmpeg`

4. Create `.env` file from template:
```bash
cp .env.example .env
```

5. Configure your `.env` with Supabase credentials

## Supabase Setup

### 1. Create Storage Bucket

In Supabase Dashboard → Storage:
- Create bucket named "music"
- Set to public if you want direct access URLs

### 2. Create Database Table

Run this SQL in Supabase SQL Editor:

```sql
CREATE TABLE songs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title TEXT NOT NULL,
    artist TEXT NOT NULL,
    album TEXT,
    duration INTEGER,
    file_url TEXT NOT NULL,
    file_hash TEXT UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_file_hash ON songs(file_hash);
```

## Usage

1. Start the watcher:
```bash
cd music_uploader
python watcher.py
```

2. Add MP3 files to the `raw_music/` folder

3. The system will automatically:
   - Detect new files
   - Optimize to AAC format
   - Extract metadata
   - Check for duplicates
   - Upload to Supabase
   - Register in database

## Configuration Options

### Direct Supabase Mode (Default)
```env
USE_EXTERNAL_BACKEND=false
```

### External Backend Mode
```env
USE_EXTERNAL_BACKEND=true
BACKEND_ENDPOINT=https://your-api.com
```

The system will POST to `/songs` endpoint with metadata JSON.

## Project Structure

```
music_uploader/
├── watcher.py              # Main file monitoring service
├── processor.py            # Audio optimization logic
├── metadata.py             # Metadata extraction & hashing
├── supabase_client.py      # Supabase integration
├── db_check.py             # Database registration logic
├── logger.py               # Logging configuration
├── config.py               # Configuration management
├── requirements.txt        # Python dependencies
├── .env.example            # Environment template
├── raw_music/              # Input folder (monitored)
├── processed_music/        # Optimized files
└── logs/                   # Application logs
```

## Logging

Logs are stored in `logs/music_uploader.log` with:
- Rotating file handler (10MB max, 5 backups)
- Structured format with timestamps
- Events logged:
  - File detected
  - File optimized
  - Duplicate skipped
  - Upload success/failure
  - Metadata registration

## Error Handling

- Corrupted files: Logged and skipped
- Upload failures: 3 retry attempts with exponential backoff
- Incomplete file copies: Waits for completion before processing
- Duplicate detection: Prevents re-uploading same content

## Troubleshooting

**FFmpeg not found:**
- Ensure FFmpeg is installed and in system PATH
- Test with: `ffmpeg -version`

**Supabase connection errors:**
- Verify credentials in `.env`
- Check network connectivity
- Ensure service key has proper permissions

**Files not processing:**
- Check logs in `logs/music_uploader.log`
- Verify file is .mp3 format
- Ensure file copy is complete

## Performance

- Target file size: 1-2MB per song (96kbps AAC)
- Processing time: ~5-10 seconds per file
- Continuous operation without crashes
- Minimal CPU/memory footprint

## License

MIT
