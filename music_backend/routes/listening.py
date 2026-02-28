from fastapi import APIRouter, HTTPException
from models.schemas import ListenStart, ListenComplete, ListeningHistory
from services.supabase_service import SupabaseService
from logger import logger

router = APIRouter(prefix="/listen", tags=["listening"])
supabase = SupabaseService()

@router.post("/start")
async def start_listening(data: ListenStart):
    """
    Record when a user starts listening to a song
    """
    try:
        logger.info(f"POST /listen/start - user={data.user_id}, song={data.song_id}")
        
        # Verify song exists
        song = supabase.get_song_by_id(data.song_id)
        if not song:
            raise HTTPException(status_code=404, detail="Song not found")
        
        # Create listening record
        record = supabase.create_listening_record({
            "user_id": data.user_id,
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
async def complete_listening(data: ListenComplete):
    """
    Record when a user completes or stops listening to a song
    """
    try:
        logger.info(f"POST /listen/complete - user={data.user_id}, song={data.song_id}, seconds={data.listened_seconds}")
        
        # Verify song exists
        song = supabase.get_song_by_id(data.song_id)
        if not song:
            raise HTTPException(status_code=404, detail="Song not found")
        
        # Create or update listening record
        record = supabase.create_listening_record({
            "user_id": data.user_id,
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
