# Phase 3: Upload Feature - Implementation Plan

## Goal
Allow admin to upload songs directly from the Flutter app, with automatic processing and embedding extraction.

## Features
1. Admin-only upload screen
2. File picker for audio files (MP3, AAC, WAV, FLAC)
3. Metadata form (Title, Artist, Album)
4. Upload to Supabase Storage
5. Backend processing (reuse existing watcher.py logic):
   - Convert to AAC 96kbps
   - Extract audio embeddings (27D vector)
   - Save to database
   - Auto-add to "Sury's Recordings" playlist
6. Progress indicator during upload
7. Preserve original song names

## Architecture

### Backend
```
POST /admin/upload
- Multipart form data (audio file + metadata)
- Admin auth required
- Returns: upload_id, processing_status

POST /admin/process/{upload_id}
- Trigger processing (convert + extract embeddings)
- Uses existing processor.py and embedding_extractor.py
- Auto-adds to "Sury's Recordings" playlist

GET /admin/uploads
- List all uploads by admin
- Shows processing status
```

### Flutter
```
lib/screens/upload_screen.dart
- File picker button
- Form: Title, Artist, Album
- Upload progress bar
- Success/error messages

lib/services/upload_service.dart
- uploadSong(file, metadata)
- Shows progress
```

### Processing Flow
1. User selects audio file
2. Fills metadata form
3. Uploads to Supabase Storage (direct from Flutter)
4. Backend triggered to process:
   - Convert to AAC using ffmpeg
   - Extract 27D embedding vector
   - Save to songs table with uploaded_by = admin_id
   - Add to "Sury's Recordings" playlist
5. Song appears in app immediately

## Reusing Existing Code

We'll reuse from `music_uploader/`:
- `processor.py` - Audio conversion logic
- `embedding_extractor.py` - Feature extraction
- `metadata.py` - Metadata extraction (optional)

Key changes:
- Don't rename files (preserve original names)
- Accept metadata from API instead of extracting
- Process single file instead of watching folder

## Implementation Steps

1. Create upload routes in backend
2. Create processing service (reuse uploader logic)
3. Add file_picker to Flutter dependencies
4. Create upload screen UI
5. Create upload service
6. Add "Upload" button to profile screen
7. Test end-to-end

## Recommendations Update

Update recommendations to use authenticated user:
- Use user_id from JWT token
- Track listening history per user
- Personalized recommendations based on user's listening patterns

---

Ready to implement?
