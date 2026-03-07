# Batch Upload Guide for Sury's Recordings

## Quick Start

### Step 1: Prepare Your Files

Name your MP3 files in one of these formats:

```
Artist - Title.mp3
```
Example: `Suryansh - Hale Dil.mp3`

OR

```
Title.mp3
```
Example: `Hale Dil.mp3` (will use "Suryansh" as default artist)

### Step 2: Place Files

Put all your MP3 files in the `raw_music` folder:
```
music_uploader/raw_music/
├── Suryansh - Song 1.mp3
├── Suryansh - Song 2.mp3
├── Song 3.mp3
└── ...
```

### Step 3: Update Admin User ID

Open `batch_upload.py` and replace the admin user ID:

```python
ADMIN_USER_ID = "your-admin-user-id-here"
```

To get your admin user ID:
1. Go to Supabase Dashboard → Authentication → Users
2. Click on your admin user
3. Copy the UUID

### Step 4: Run Batch Upload

```bash
cd music_uploader
python batch_upload.py
```

## What It Does

The script will automatically:

1. ✅ Extract artist and title from filename
2. ✅ Convert MP3 to AAC 96kbps (smaller file size)
3. ✅ Extract audio metadata (duration, etc.)
4. ✅ Generate 27D audio embeddings for recommendations
5. ✅ Check for duplicates (skips if already uploaded)
6. ✅ Upload to Supabase Storage
7. ✅ Add to database with your album art
8. ✅ Add to "Sury's Recordings" playlist
9. ✅ Delete original file after successful upload

## Features

- **Smart Metadata**: Extracts from filename or ID3 tags
- **Duplicate Detection**: Won't upload the same song twice
- **Album Art**: Automatically sets your profile picture
- **Playlist Assignment**: Adds to "Sury's Recordings"
- **Progress Tracking**: Shows detailed logs for each file
- **Error Handling**: Continues even if one file fails

## Example Output

```
============================================================
BATCH UPLOAD TO SURY'S RECORDINGS
============================================================
Playlist ID: abc123...
Found 10 MP3 file(s) to process

============================================================
Processing: Suryansh - Hale Dil.mp3
============================================================
Parsed - Artist: Suryansh, Title: Hale Dil
✓ Audio optimized
✓ Hash generated: dffa96fca91a9560...
✓ Embedding extracted
✓ Uploaded to storage
✓ SUCCESS: Hale Dil

[2/10] Processing...
...

============================================================
BATCH UPLOAD COMPLETE
============================================================
✓ Successful: 8
⚠ Skipped (duplicates): 1
✗ Failed: 1
Total: 10
============================================================
```

## Tips

1. **Filename Format**: Use "Artist - Title.mp3" for best results
2. **File Quality**: Higher quality MP3s work better for embeddings
3. **Batch Size**: Process 10-20 files at a time for easier monitoring
4. **Check Logs**: Review `logs/music_uploader.log` for details
5. **Backup**: Keep original files until you verify uploads

## Troubleshooting

**"Playlist not found"**
- Run migration `003_add_playlists.sql` in Supabase

**"Permission denied"**
- Update `ADMIN_USER_ID` in `batch_upload.py`
- Ensure your user has admin role

**"Duplicate skipped"**
- Song already exists (based on audio hash)
- This is normal and prevents duplicates

**"Failed to extract embedding"**
- File might be corrupted
- Try re-downloading or re-encoding the MP3

## Alternative: Use Watcher

For automatic uploads as you add files:

```bash
python watcher.py
```

Then just drop MP3 files into `raw_music` folder and they'll be processed automatically!
