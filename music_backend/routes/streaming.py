from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
import httpx
from services.supabase_service import SupabaseService
from logger import logger

router = APIRouter(prefix="/stream", tags=["streaming"])
supabase = SupabaseService()

@router.get("/{song_id}")
async def stream_song(song_id: str, request: Request):
    """
    Stream song with Range request support for progressive playback
    Supports seeking and chunked delivery
    """
    try:
        logger.info(f"GET /stream/{song_id}")
        
        # Get song metadata
        song = supabase.get_song_by_id(song_id)
        if not song:
            raise HTTPException(status_code=404, detail="Song not found")
        
        # Get file path
        file_url = song["file_url"]
        if "/object/public/" in file_url:
            file_path = file_url.split(f"/object/public/{supabase.bucket_name}/")[1]
        else:
            file_path = f"songs/{song['file_hash']}.m4a"
        
        # Generate signed URL
        signed_url = supabase.generate_signed_url(file_path)
        
        # Get Range header from client request
        range_header = request.headers.get("range")
        
        # Prepare headers for Supabase request
        headers = {}
        if range_header:
            headers["Range"] = range_header
        
        # Stream from Supabase Storage
        async with httpx.AsyncClient() as client:
            response = await client.get(signed_url, headers=headers)
            
            # Prepare response headers
            response_headers = {
                "Content-Type": "audio/mp4",
                "Accept-Ranges": "bytes",
                "Cache-Control": "public, max-age=3600"
            }
            
            # Copy relevant headers from Supabase response
            if "Content-Length" in response.headers:
                response_headers["Content-Length"] = response.headers["Content-Length"]
            if "Content-Range" in response.headers:
                response_headers["Content-Range"] = response.headers["Content-Range"]
            
            # Determine status code
            status_code = 206 if range_header else 200
            
            # Stream the content
            async def stream_content():
                async for chunk in response.aiter_bytes(chunk_size=8192):
                    yield chunk
            
            return StreamingResponse(
                stream_content(),
                status_code=status_code,
                headers=response_headers,
                media_type="audio/mp4"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error streaming song {song_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to stream song")
