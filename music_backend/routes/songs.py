from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from models.schemas import SongList, SongDetail
from services.supabase_service import SupabaseService
from config import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE
from logger import logger
from functools import lru_cache
from datetime import datetime, timedelta

router = APIRouter(prefix="/songs", tags=["songs"])
supabase = SupabaseService()

# Cache for streaming URLs (expires after 50 minutes, signed URLs valid for 1 hour)
_url_cache = {}
_cache_expiry = {}

def get_cached_streaming_url(song_id: str, file_path: str) -> Optional[str]:
    """Get cached streaming URL if still valid"""
    if song_id in _url_cache and song_id in _cache_expiry:
        if datetime.now() < _cache_expiry[song_id]:
            logger.info(f"Using cached streaming URL for song {song_id}")
            return _url_cache[song_id]
    return None

def cache_streaming_url(song_id: str, url: str):
    """Cache streaming URL for 50 minutes"""
    _url_cache[song_id] = url
    _cache_expiry[song_id] = datetime.now() + timedelta(minutes=50)

@router.get("", response_model=SongList)
async def get_songs(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE, description="Items per page"),
    query: Optional[str] = Query(None, description="Search by title, artist, or album")
):
    """
    Get paginated list of songs with optional search
    """
    try:
        logger.info(f"GET /songs - page={page}, page_size={page_size}, query={query}")
        result = supabase.get_songs(page=page, page_size=page_size, query=query)
        return result
    except Exception as e:
        logger.error(f"Error in GET /songs: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch songs")

@router.get("/{song_id}", response_model=SongDetail)
async def get_song(song_id: str):
    """
    Get detailed song metadata with signed streaming URL optimized for progressive streaming
    """
    try:
        logger.info(f"GET /songs/{song_id}")
        
        # Get song metadata
        song = supabase.get_song_by_id(song_id)
        
        if not song:
            raise HTTPException(status_code=404, detail="Song not found")
        
        # Extract file path from file_url or use file_hash
        file_url = song["file_url"]
        file_hash = song["file_hash"]
        
        # Determine the correct path (prioritize songs/ prefix)
        file_path = f"songs/{file_hash}.m4a"
        
        # If file_url contains a path, extract it
        if "/object/public/" in file_url:
            try:
                extracted_path = file_url.split(f"/object/public/{supabase.bucket_name}/")[1]
                file_path = extracted_path
            except:
                pass
        
        # Check cache first
        streaming_url = get_cached_streaming_url(song_id, file_path)
        
        if not streaming_url:
            # Generate signed URL
            streaming_url = supabase.generate_signed_url(file_path)
            # Cache it
            cache_streaming_url(song_id, streaming_url)
        
        return {
            **song,
            "streaming_url": streaming_url
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in GET /songs/{song_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch song details")
