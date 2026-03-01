"""
Playlist routes - simplified for Phase 2
"""
from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import HTTPAuthorizationCredentials
import httpx
from config import SUPABASE_URL, SUPABASE_SERVICE_KEY
from middleware.auth_middleware import security, get_current_user
from logger import logger

router = APIRouter(prefix="/playlists", tags=["Playlists"])

# Supabase REST API URL
REST_URL = f"{SUPABASE_URL}/rest/v1"
HEADERS = {
    "apikey": SUPABASE_SERVICE_KEY,
    "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}",
    "Content-Type": "application/json"
}


@router.get("")
async def get_playlists(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Get all playlists for current user
    
    Requires: Bearer token
    """
    try:
        user = await get_current_user(credentials)
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{REST_URL}/playlists?owner_id=eq.{user['id']}&order=created_at",
                headers=HEADERS
            )
            response.raise_for_status()
        
        return {
            "playlists": response.json()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching playlists: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch playlists"
        )


@router.get("/{playlist_id}/songs")
async def get_playlist_songs(
    playlist_id: str,
    page: int = 1,
    page_size: int = 20
):
    """
    Get songs in a playlist with pagination
    
    - **playlist_id**: Playlist UUID
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20)
    """
    try:
        offset = (page - 1) * page_size
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Get songs with pagination
            songs_response = await client.get(
                f"{REST_URL}/playlist_songs?playlist_id=eq.{playlist_id}&select=song_id,position,songs(*)&order=position&limit={page_size}&offset={offset}",
                headers=HEADERS
            )
            songs_response.raise_for_status()
            
            songs_data = songs_response.json()
            songs = [item["songs"] for item in songs_data] if songs_data else []
            
            # Get total count
            count_response = await client.get(
                f"{REST_URL}/playlist_songs?playlist_id=eq.{playlist_id}&select=*",
                headers={**HEADERS, "Prefer": "count=exact"}
            )
            total = int(count_response.headers.get("Content-Range", "0-0/0").split("/")[1])
        
        return {
            "songs": songs,
            "page": page,
            "page_size": page_size,
            "total": total,
            "has_more": (offset + page_size) < total
        }
        
    except Exception as e:
        logger.error(f"Error fetching playlist songs: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch playlist songs"
        )
