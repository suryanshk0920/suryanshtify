"""
Batch Upload Script for Sury's Recordings
==========================================

Usage:
1. Name your files as: "Artist - Title.mp3" or "Title.mp3"
2. Put them in the raw_music folder
3. Run: python batch_upload.py

The script will:
- Extract metadata from filenames
- Convert to AAC 96kbps
- Extract audio embeddings
- Upload to Supabase
- Add to "Sury's Recordings" playlist
- Set album art automatically
"""

import os
import sys
from pathlib import Path
from processor import optimize_audio
from metadata import extract_metadata, generate_file_hash
from embedding_extractor import extract_audio_embedding
from supabase_client import SupabaseClient
from config import RAW_MUSIC_FOLDER, SUPABASE_URL, SUPABASE_SERVICE_KEY
from logger import logger
import requests

# Admin user ID - get from your Supabase auth.users table
ADMIN_USER_ID = "c35c3bbb-7d44-4577-899d-8218f74dd29a"  # Replace with your admin user ID

# Album art URL for Sury's recordings
ALBUM_ART_URL = "https://czudbiktvtbescukrvep.supabase.co/storage/v1/object/public/album-art/sury-profile.jpeg"

def parse_filename(filename: str) -> dict:
    """
    Parse filename to extract artist and title
    
    Formats supported:
    - "Artist - Title.mp3" -> artist="Artist", title="Title"
    - "Title.mp3" -> artist="Suryansh", title="Title"
    
    Supports: .mp3, .mp4, .m4a, .aac, .mpeg, .wav, .flac, .ogg
    """
    # Remove extension
    name = os.path.splitext(filename)[0]
    
    if " - " in name:
        parts = name.split(" - ", 1)
        return {
            "artist": parts[0].strip(),
            "title": parts[1].strip()
        }
    else:
        return {
            "artist": "Suryansh",  # Default artist
            "title": name.strip()
        }

def get_surys_playlist_id():
    """Get the ID of Sury's Recordings playlist"""
    try:
        headers = {
            "apikey": SUPABASE_SERVICE_KEY,
            "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}",
            "Content-Type": "application/json"
        }
        
        url = f"{SUPABASE_URL}/rest/v1/playlists"
        params = {"name": "eq.Sury's Recordings", "select": "id"}
        
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        
        playlists = response.json()
        if playlists:
            return playlists[0]['id']
        
        logger.error("Sury's Recordings playlist not found!")
        return None
    
    except Exception as e:
        logger.error(f"Error getting playlist ID: {e}")
        return None

def add_to_playlist(song_id: str, playlist_id: str):
    """Add song to playlist"""
    try:
        headers = {
            "apikey": SUPABASE_SERVICE_KEY,
            "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}",
            "Content-Type": "application/json"
        }
        
        url = f"{SUPABASE_URL}/rest/v1/playlist_songs"
        data = {
            "playlist_id": playlist_id,
            "song_id": song_id
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        logger.info(f"Song added to playlist: {song_id}")
        return True
    
    except Exception as e:
        logger.error(f"Error adding to playlist: {e}")
        return False

def insert_song_with_playlist(metadata: dict, playlist_id: str) -> bool:
    """Insert song and add to playlist"""
    try:
        headers = {
            "apikey": SUPABASE_SERVICE_KEY,
            "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}",
            "Content-Type": "application/json",
            "Prefer": "return=representation"
        }
        
        # Add uploaded_by and album_art
        metadata['uploaded_by'] = ADMIN_USER_ID
        metadata['album_art'] = ALBUM_ART_URL
        
        # Insert song
        url = f"{SUPABASE_URL}/rest/v1/songs"
        response = requests.post(url, headers=headers, json=metadata)
        response.raise_for_status()
        
        song = response.json()[0]
        song_id = song['id']
        logger.info(f"Song inserted: {metadata['title']} (ID: {song_id})")
        
        # Add to playlist
        add_to_playlist(song_id, playlist_id)
        
        return True
    
    except Exception as e:
        logger.error(f"Error inserting song: {e}")
        return False

def process_file(file_path: str, playlist_id: str, supabase_client: SupabaseClient):
    """Process a single music file"""
    try:
        filename = os.path.basename(file_path)
        logger.info(f"\n{'='*60}")
        logger.info(f"Processing: {filename}")
        logger.info(f"{'='*60}")
        
        # Parse filename for metadata
        parsed = parse_filename(filename)
        logger.info(f"Parsed - Artist: {parsed['artist']}, Title: {parsed['title']}")
        
        # Extract full metadata from file
        file_metadata = extract_metadata(file_path)
        
        # Override with parsed data if available
        if parsed['title']:
            file_metadata['title'] = parsed['title']
        if parsed['artist']:
            file_metadata['artist'] = parsed['artist']
        
        logger.info(f"Final metadata - {file_metadata['title']} by {file_metadata['artist']}")
        
        # Optimize audio
        output_filename = os.path.splitext(filename)[0] + ".m4a"
        optimized_path = optimize_audio(file_path, output_filename)
        logger.info(f"✓ Audio optimized")
        
        # Extract duration from CONVERTED file (more accurate)
        try:
            converted_metadata = extract_metadata(optimized_path)
            file_metadata['duration'] = converted_metadata['duration']
            logger.info(f"✓ Duration from converted file: {file_metadata['duration']}s")
        except Exception as e:
            logger.warning(f"Could not extract duration from converted file: {e}")
        
        # Generate hash
        file_hash = generate_file_hash(optimized_path)
        logger.info(f"✓ Hash generated: {file_hash[:16]}...")
        
        # Check for duplicates
        if supabase_client.check_duplicate(file_hash):
            logger.warning(f"⚠ Duplicate skipped: {filename}")
            os.remove(optimized_path)
            return False
        
        # Extract embedding
        logger.info("Extracting audio embedding...")
        embedding = extract_audio_embedding(file_path)
        logger.info(f"✓ Embedding extracted")
        
        # Upload to storage
        storage_path = f"songs/{file_hash}.m4a"
        file_url = supabase_client.upload_file(optimized_path, storage_path)
        logger.info(f"✓ Uploaded to storage")
        
        # Prepare full metadata
        full_metadata = {
            "title": file_metadata["title"],
            "artist": file_metadata["artist"],
            "album": file_metadata.get("album", "Sury's Recordings"),
            "duration": file_metadata["duration"],
            "file_url": file_url,
            "file_hash": file_hash,
            "embedding": embedding
        }
        
        # Insert to database and add to playlist
        success = insert_song_with_playlist(full_metadata, playlist_id)
        
        if success:
            logger.info(f"✓ SUCCESS: {file_metadata['title']}")
            # Delete original file after successful upload
            try:
                os.remove(file_path)
                logger.info(f"✓ Original file deleted")
            except:
                pass
        
        # Clean up optimized file
        try:
            os.remove(optimized_path)
        except:
            pass
        
        return success
    
    except Exception as e:
        logger.error(f"✗ FAILED: {filename} - {e}")
        return False

def main():
    """Main batch upload function"""
    logger.info("="*60)
    logger.info("BATCH UPLOAD TO SURY'S RECORDINGS")
    logger.info("="*60)
    
    # Get playlist ID
    playlist_id = get_surys_playlist_id()
    if not playlist_id:
        logger.error("Cannot proceed without playlist ID")
        return
    
    logger.info(f"Playlist ID: {playlist_id}")
    
    # Check if folder exists
    if not os.path.exists(RAW_MUSIC_FOLDER):
        logger.error(f"Folder does not exist: {RAW_MUSIC_FOLDER}")
        logger.info(f"Current directory: {os.getcwd()}")
        logger.info(f"Creating folder: {RAW_MUSIC_FOLDER}")
        os.makedirs(RAW_MUSIC_FOLDER, exist_ok=True)
    
    logger.info(f"Scanning folder: {os.path.abspath(RAW_MUSIC_FOLDER)}")
    
    # Get all audio files (multiple formats)
    all_files = os.listdir(RAW_MUSIC_FOLDER)
    logger.info(f"All files in folder: {all_files}")
    
    # Supported audio formats
    audio_extensions = ('.mp3', '.mp4', '.m4a', '.aac', '.mpeg', '.wav', '.flac', '.ogg')
    
    audio_files = [
        os.path.join(RAW_MUSIC_FOLDER, f)
        for f in all_files
        if f.lower().endswith(audio_extensions) and os.path.isfile(os.path.join(RAW_MUSIC_FOLDER, f))
    ]
    
    if not audio_files:
        logger.info(f"No audio files found. Supported formats: {', '.join(audio_extensions)}")
        return
    
    logger.info(f"\nFound {len(audio_files)} audio file(s) to process\n")
    
    # Process each file
    supabase_client = SupabaseClient()
    success_count = 0
    failed_count = 0
    skipped_count = 0
    
    for i, file_path in enumerate(audio_files, 1):
        logger.info(f"\n[{i}/{len(audio_files)}] Processing...")
        result = process_file(file_path, playlist_id, supabase_client)
        
        if result:
            success_count += 1
        elif "Duplicate" in str(result):
            skipped_count += 1
        else:
            failed_count += 1
    
    # Summary
    logger.info("\n" + "="*60)
    logger.info("BATCH UPLOAD COMPLETE")
    logger.info("="*60)
    logger.info(f"✓ Successful: {success_count}")
    logger.info(f"⚠ Skipped (duplicates): {skipped_count}")
    logger.info(f"✗ Failed: {failed_count}")
    logger.info(f"Total: {len(audio_files)}")
    logger.info("="*60)

if __name__ == "__main__":
    main()
