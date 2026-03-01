from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPAuthorizationCredentials
from models.schemas import ListenStart, ListenComplete, ListeningHistory
from services.supabase_service import SupabaseService
from middleware.auth_middleware import security, get_current_user
from logger import logger

router = APIRouter(prefix="/listen", tags=["listening"])
supabase = SupabaseService()

@router.post("/start")
async def start_listening(
    data: ListenStart,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Record when a user starts listening to a song
    
    Requires: Bearer token (any authenticated user)
    """
    try:
        # Get authenticated user from token
        user = await get_current_user(credentials)
        user_id = user['id']
        
        logger.info(f"POST /listen/start - user={user_id}, song={data.song_id}")
        
        # Verify song exists
        song = supabase.get_song_by_id(data.song_id)
        if not song:
            raise HTTPException(status_code=404, detail="Song not found")
        
        # Create listening record
        record = supabase.create_listening_record({
            "user_id": user_id,
            "song_id": data.song_id,
            "listened_seconds": 0,
            "completed": False,
            "created_at": data.started_at.isoformat()
        })
        
        return {"message": "Listening session started", "record_id": record.get("id")}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in POST /listen/start: {e}")
        raise HTTPException(status_code=500, detail="Failed to start listening session")

@router.post("/complete")
async def complete_listening(
    data: ListenComplete,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Record when a user completes or stops listening to a song
    
    Requires: Bearer token (any authenticated user)
    """
    try:
        # Get authenticated user from token
        user = await get_current_user(credentials)
        user_id = user['id']
        
        logger.info(f"POST /listen/complete - user={user_id}, song={data.song_id}, seconds={data.listened_seconds}")
        
        # Verify song exists
        song = supabase.get_song_by_id(data.song_id)
        if not song:
            raise HTTPException(status_code=404, detail="Song not found")
        
        # Create or update listening record
        record = supabase.create_listening_record({
            "user_id": user_id,
            "song_id": data.song_id,
            "listened_seconds": data.listened_seconds,
            "completed": data.completed
        })
        
        return {"message": "Listening session recorded", "record_id": record.get("id")}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in POST /listen/complete: {e}")
        raise HTTPException(status_code=500, detail="Failed to record listening session")
