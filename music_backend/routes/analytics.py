"""
Analytics routes - Admin only
"""
from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import HTTPAuthorizationCredentials
import httpx
from config import SUPABASE_URL, SUPABASE_SERVICE_KEY
from middleware.auth_middleware import security, require_admin
from logger import logger
from datetime import datetime, timedelta

router = APIRouter(prefix="/analytics", tags=["Analytics"])

REST_URL = f"{SUPABASE_URL}/rest/v1"
HEADERS = {
    "apikey": SUPABASE_SERVICE_KEY,
    "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}"
}


@router.get("/overview")
async def get_analytics_overview(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Get analytics overview (Admin only)
    
    Returns:
    - Total unique listeners
    - Total plays
    - Most popular song
    - Recent activity
    
    Requires: Bearer token (admin role)
    """
    try:
        user = await require_admin(credentials)
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Get total unique listeners
            listeners_response = await client.get(
                f"{REST_URL}/listening_history?select=user_id",
                headers=HEADERS
            )
            
            unique_listeners = set()
            if listeners_response.status_code == 200:
                for record in listeners_response.json():
                    if record.get('user_id'):
                        unique_listeners.add(record['user_id'])
            
            # Get total plays
            plays_response = await client.get(
                f"{REST_URL}/listening_history?select=id",
                headers={**HEADERS, "Prefer": "count=exact"}
            )
            total_plays = int(plays_response.headers.get("Content-Range", "0-0/0").split("/")[1])
            
            # Get most popular song
            popular_response = await client.get(
                f"{REST_URL}/listening_history?select=song_id,songs(title,artist)&limit=1000",
                headers=HEADERS
            )
            
            song_plays = {}
            if popular_response.status_code == 200:
                for record in popular_response.json():
                    song_id = record.get('song_id')
                    if song_id:
                        song_plays[song_id] = song_plays.get(song_id, 0) + 1
            
            most_popular = None
            if song_plays:
                top_song_id = max(song_plays, key=song_plays.get)
                # Get song details
                song_response = await client.get(
                    f"{REST_URL}/songs?id=eq.{top_song_id}",
                    headers=HEADERS
                )
                if song_response.status_code == 200 and song_response.json():
                    song = song_response.json()[0]
                    most_popular = {
                        "song": song,
                        "play_count": song_plays[top_song_id]
                    }
            
            # Get recent activity (last 7 days)
            week_ago = (datetime.utcnow() - timedelta(days=7)).isoformat()
            recent_response = await client.get(
                f"{REST_URL}/listening_history?created_at=gte.{week_ago}&select=id",
                headers={**HEADERS, "Prefer": "count=exact"}
            )
            recent_plays = int(recent_response.headers.get("Content-Range", "0-0/0").split("/")[1])
            
            return {
                "total_listeners": len(unique_listeners),
                "total_plays": total_plays,
                "most_popular_song": most_popular,
                "recent_plays_7d": recent_plays
            }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching analytics overview: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch analytics"
        )


@router.get("/listeners")
async def get_listeners(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Get list of listeners with play counts (Admin only)
    
    Requires: Bearer token (admin role)
    """
    try:
        user = await require_admin(credentials)
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Get all listening history with user info
            response = await client.get(
                f"{REST_URL}/listening_history?select=user_id,created_at&order=created_at.desc&limit=1000",
                headers=HEADERS
            )
            
            logger.info(f"Listening history response: {response.status_code}")
            
            if response.status_code != 200:
                logger.error(f"Failed to fetch listening history: {response.text}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to fetch listeners"
                )
            
            records = response.json()
            logger.info(f"Found {len(records)} listening records")
            
            # Aggregate by user
            user_stats = {}
            for record in records:
                user_id = record.get('user_id')
                if not user_id:
                    continue
                
                if user_id not in user_stats:
                    # Get user profile separately
                    try:
                        profile_response = await client.get(
                            f"{REST_URL}/user_profiles?id=eq.{user_id}",
                            headers=HEADERS
                        )
                        
                        profile = {}
                        if profile_response.status_code == 200 and profile_response.json():
                            profile = profile_response.json()[0]
                            logger.info(f"Found profile for user {user_id}: {profile.get('display_name')}")
                        else:
                            logger.warning(f"No profile found for user {user_id}")
                        
                        user_stats[user_id] = {
                            "user_id": user_id,
                            "display_name": profile.get('display_name', f'User {user_id[:8]}'),
                            "email": profile.get('email', 'No email'),
                            "play_count": 0,
                            "last_played": None
                        }
                    except Exception as e:
                        logger.error(f"Error fetching profile for {user_id}: {str(e)}")
                        user_stats[user_id] = {
                            "user_id": user_id,
                            "display_name": f'User {user_id[:8]}',
                            "email": 'No email',
                            "play_count": 0,
                            "last_played": None
                        }
                
                user_stats[user_id]["play_count"] += 1
                
                # Update last played
                created_at = record.get('created_at')
                if created_at:
                    if not user_stats[user_id]["last_played"] or created_at > user_stats[user_id]["last_played"]:
                        user_stats[user_id]["last_played"] = created_at
            
            # Convert to list and sort by play count
            listeners = list(user_stats.values())
            listeners.sort(key=lambda x: x["play_count"], reverse=True)
            
            logger.info(f"Returning {len(listeners)} unique listeners")
            
            return {
                "listeners": listeners,
                "total": len(listeners)
            }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching listeners: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch listeners: {str(e)}"
        )


@router.get("/songs")
async def get_song_analytics(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Get analytics for all songs (Admin only)
    
    Returns play counts for each song
    
    Requires: Bearer token (admin role)
    """
    try:
        user = await require_admin(credentials)
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Get all songs uploaded by admin
            songs_response = await client.get(
                f"{REST_URL}/songs?uploaded_by=eq.{user['id']}&order=created_at.desc",
                headers=HEADERS
            )
            
            if songs_response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to fetch songs"
                )
            
            songs = songs_response.json()
            
            # Get play counts for each song
            plays_response = await client.get(
                f"{REST_URL}/listening_history?select=song_id&limit=10000",
                headers=HEADERS
            )
            
            song_plays = {}
            if plays_response.status_code == 200:
                for record in plays_response.json():
                    song_id = record.get('song_id')
                    if song_id:
                        song_plays[song_id] = song_plays.get(song_id, 0) + 1
            
            # Add play counts to songs
            for song in songs:
                song['play_count'] = song_plays.get(song['id'], 0)
            
            # Sort by play count
            songs.sort(key=lambda x: x['play_count'], reverse=True)
            
            return {
                "songs": songs,
                "total": len(songs)
            }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching song analytics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch song analytics"
        )


@router.get("/songs/{song_id}")
async def get_song_detail_analytics(
    song_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Get detailed analytics for a specific song (Admin only)
    
    Requires: Bearer token (admin role)
    """
    try:
        user = await require_admin(credentials)
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Get song details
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
            
            # Get listening history for this song
            history_response = await client.get(
                f"{REST_URL}/listening_history?song_id=eq.{song_id}&select=user_id,created_at,completed,user_profiles(display_name)&order=created_at.desc",
                headers=HEADERS
            )
            
            plays = []
            unique_listeners = set()
            completed_plays = 0
            
            if history_response.status_code == 200:
                for record in history_response.json():
                    user_id = record.get('user_id')
                    if user_id:
                        unique_listeners.add(user_id)
                    
                    if record.get('completed'):
                        completed_plays += 1
                    
                    profile = record.get('user_profiles', {})
                    plays.append({
                        "user": profile.get('display_name', 'Unknown'),
                        "played_at": record.get('created_at'),
                        "completed": record.get('completed', False)
                    })
            
            return {
                "song": song,
                "total_plays": len(plays),
                "unique_listeners": len(unique_listeners),
                "completed_plays": completed_plays,
                "completion_rate": (completed_plays / len(plays) * 100) if plays else 0,
                "recent_plays": plays[:20]
            }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching song analytics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch song analytics"
        )
