"""
Admin routes - Upload and management
"""
from fastapi import APIRouter, HTTPException, status, Depends, UploadFile, File, Form
from fastapi.security import HTTPAuthorizationCredentials
from typing import Optional
import os
import hashlib
import httpx
import tempfile
import shutil
import sys
from config import SUPABASE_URL, SUPABASE_SERVICE_KEY, STORAGE_BUCKET_NAME
from middleware.auth_middleware import security, require_admin
from services.audio_processor import optimize_audio, get_audio_duration
from logger import logger

# Add music_uploader to path for embedding extraction
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'music_uploader'))
from embedding_extractor import extract_audio_embedding

router = APIRouter(prefix="/admin", tags=["Admin"])

# Supabase URLs
STORAGE_URL = f"{SUPABASE_URL}/storage/v1"
REST_URL = f"{SUPABASE_URL}/rest/v1"
HEADERS = {
    "apikey": SUPABASE_SERVICE_KEY,
    "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}"
}


def generate_file_hash(file_path: str) -> str:
    """Generate SHA256 hash of file"""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


@router.post("/upload")
async def upload_song(
    file: UploadFile = File(...),
    title: str = Form(...),
    artist: str = Form(...),
    album: Optional[str] = Form(None),
    is_my_recording: bool = Form(True),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Upload a new song (Admin only)
    
    - **file**: Audio file (MP3, AAC, WAV, FLAC)
    - **title**: Song title
    - **artist**: Artist name
    - **album**: Album name (optional)
    
    Requires: Bearer token (admin role)
    """
    import tempfile
    import shutil
    
    temp_dir = None
    
    try:
        # Verify admin
        user = await require_admin(credentials)
        
        # Validate file type
        allowed_extensions = ['.mp3', '.aac', '.wav', '.flac', '.m4a']
        file_ext = os.path.splitext(file.filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Create temp directory
        temp_dir = tempfile.mkdtemp(prefix="upload_")
        
        # Save uploaded file
        input_path = os.path.join(temp_dir, file.filename)
        file_content = await file.read()
        with open(input_path, 'wb') as f:
            f.write(file_content)
        
        logger.info(f"Processing upload: {file.filename} ({len(file_content)} bytes)")
        
        # Step 1: Convert to AAC 96kbps (preserve title in filename)
        safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()
        output_filename = f"{safe_title}.m4a"
        optimized_path = optimize_audio(input_path, output_filename, temp_dir)
        
        if not optimized_path or not os.path.exists(optimized_path):
            raise Exception("Audio conversion failed")
        
        logger.info(f"Audio optimized: {output_filename}")
        
        # Step 2: Generate file hash
        file_hash = generate_file_hash(optimized_path)
        
        # Step 3: Check for duplicates
        async with httpx.AsyncClient(timeout=30.0) as client:
            dup_check = await client.get(
                f"{REST_URL}/songs?file_hash=eq.{file_hash}&select=id",
                headers=HEADERS
            )
            
            if dup_check.status_code == 200 and dup_check.json():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="This song already exists in the database"
                )
        
        # Step 4: Extract embeddings from original file
        logger.info("Extracting audio embeddings...")
        embedding = extract_audio_embedding(input_path)
        
        if embedding is None or len(embedding) != 27:
            logger.warning("Embedding extraction failed, using zeros")
            embedding = [0.0] * 27
        
        # Step 5: Upload to Supabase Storage
        storage_path = f"songs/{file_hash}.m4a"
        
        with open(optimized_path, 'rb') as f:
            processed_content = f.read()
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            upload_response = await client.post(
                f"{STORAGE_URL}/object/{STORAGE_BUCKET_NAME}/{storage_path}",
                headers={
                    **HEADERS,
                    "Content-Type": "audio/mp4"
                },
                content=processed_content
            )
            
            if upload_response.status_code not in [200, 201]:
                logger.error(f"Storage upload failed: {upload_response.text}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to upload file to storage"
                )
            
            file_url = f"{SUPABASE_URL}/storage/v1/object/public/{STORAGE_BUCKET_NAME}/{storage_path}"
            logger.info(f"File uploaded: {file_url}")
            
            # Step 6: Get duration
            duration = get_audio_duration(optimized_path)
            
            # Step 7: Create song record
            song_data = {
                "title": title,
                "artist": artist,
                "album": album or "Unknown",
                "file_url": file_url,
                "file_hash": file_hash,
                "duration": duration,
                "uploaded_by": user["id"],
                "embedding": embedding
            }
            
            db_response = await client.post(
                f"{REST_URL}/songs",
                headers={**HEADERS, "Content-Type": "application/json", "Prefer": "return=representation"},
                json=song_data
            )
            
            if db_response.status_code not in [200, 201]:
                logger.error(f"Database insert failed: {db_response.text}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to create song record"
                )
            
            song_record = db_response.json()[0] if db_response.json() else song_data
            song_id = song_record.get("id")
            
            # Step 8: Add to appropriate playlist based on is_my_recording flag
            if is_my_recording:
                playlist_name = "Sury's Recordings"
            else:
                playlist_name = "All Songs"
            
            playlist_response = await client.get(
                f"{REST_URL}/playlists?owner_id=eq.{user['id']}&name=eq.{playlist_name}",
                headers=HEADERS
            )
            
            if playlist_response.status_code == 200 and playlist_response.json():
                playlist_id = playlist_response.json()[0]["id"]
                
                # Get max position
                max_pos_response = await client.get(
                    f"{REST_URL}/playlist_songs?playlist_id=eq.{playlist_id}&select=position&order=position.desc&limit=1",
                    headers=HEADERS
                )
                
                next_position = 0
                if max_pos_response.status_code == 200 and max_pos_response.json():
                    next_position = max_pos_response.json()[0]["position"] + 1
                
                # Add song to playlist
                await client.post(
                    f"{REST_URL}/playlist_songs",
                    headers={**HEADERS, "Content-Type": "application/json"},
                    json={
                        "playlist_id": playlist_id,
                        "song_id": song_id,
                        "position": next_position
                    }
                )
                
                logger.info(f"Song added to {playlist_name} playlist")
        
        logger.info(f"Upload complete: {title} by {artist} (ID: {song_id})")
        
        return {
            "message": "Song uploaded and processed successfully",
            "song": song_record
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Upload failed: {str(e)}"
        )
    finally:
        # Cleanup temp directory
        if temp_dir and os.path.exists(temp_dir):
            try:
                shutil.rmtree(temp_dir)
            except:
                pass


@router.get("/songs")
async def get_admin_songs(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Get all songs uploaded by admin
    
    Requires: Bearer token (admin role)
    """
    try:
        user = await require_admin(credentials)
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{REST_URL}/songs?uploaded_by=eq.{user['id']}&order=created_at.desc",
                headers=HEADERS
            )
            response.raise_for_status()
        
        return {
            "songs": response.json(),
            "total": len(response.json())
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching admin songs: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch songs"
        )


@router.delete("/songs/{song_id}")
async def delete_song(
    song_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Delete a song (Admin only)
    
    - **song_id**: Song UUID
    
    Requires: Bearer token (admin role)
    """
    try:
        user = await require_admin(credentials)
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Get song details - admin can delete any song
            song_response = await client.get(
                f"{REST_URL}/songs?id=eq.{song_id}",
                headers=HEADERS
            )
            
            if song_response.status_code != 200 or not song_response.json():
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Song not found"
                )
            
            song = song_response.json()[0]
            file_hash = song.get("file_hash")
            
            # Step 1: Delete listening history for this song
            try:
                await client.delete(
                    f"{REST_URL}/listening_history?song_id=eq.{song_id}",
                    headers=HEADERS
                )
                logger.info(f"Deleted listening history for song: {song_id}")
            except Exception as e:
                logger.warning(f"Failed to delete listening history: {str(e)}")
            
            # Step 2: Delete from playlist_songs
            try:
                await client.delete(
                    f"{REST_URL}/playlist_songs?song_id=eq.{song_id}",
                    headers=HEADERS
                )
                logger.info(f"Deleted from playlists: {song_id}")
            except Exception as e:
                logger.warning(f"Failed to delete from playlists: {str(e)}")
            
            # Step 3: Delete from storage
            if file_hash:
                storage_path = f"songs/{file_hash}.m4a"
                try:
                    await client.delete(
                        f"{STORAGE_URL}/object/{STORAGE_BUCKET_NAME}/{storage_path}",
                        headers=HEADERS
                    )
                    logger.info(f"Deleted file from storage: {storage_path}")
                except Exception as e:
                    logger.warning(f"Failed to delete file from storage: {str(e)}")
            
            # Step 4: Delete from database
            delete_response = await client.delete(
                f"{REST_URL}/songs?id=eq.{song_id}",
                headers=HEADERS
            )
            
            logger.info(f"Delete response status: {delete_response.status_code}")
            logger.info(f"Delete response body: {delete_response.text}")
            
            if delete_response.status_code not in [200, 204]:
                logger.error(f"Database delete failed: {delete_response.text}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Failed to delete song from database: {delete_response.text}"
                )
            
            logger.info(f"Song deleted: {song_id} by admin {user['id']}")
            
            return {
                "message": "Song deleted successfully"
            }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting song: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete song: {str(e)}"
        )
