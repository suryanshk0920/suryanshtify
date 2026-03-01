from fastapi import APIRouter, HTTPException, Query, Depends
from fastapi.security import HTTPAuthorizationCredentials
from models.schemas import RecommendationList
from services.supabase_service import SupabaseService
from services.hybrid_recommendation_engine import HybridRecommendationEngine
from services.cache_service import CacheService
from middleware.auth_middleware import security, get_optional_user
from logger import logger

router = APIRouter(prefix="/recommendations", tags=["recommendations"])
supabase = SupabaseService()
recommendation_engine = HybridRecommendationEngine(supabase)
cache_service = CacheService(supabase)

@router.get("", response_model=RecommendationList)
async def get_recommendations(
    limit: int = Query(20, ge=1, le=50, description="Number of recommendations"),
    use_cache: bool = Query(True, description="Use cached recommendations if available"),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Get personalized hybrid recommendations for authenticated user
    
    Hybrid scoring:
    - Behavior score (50%): Based on listening patterns
    - Content similarity (30%): Audio feature similarity
    - Trending score (20%): Recent popularity
    
    Cached recommendations updated every 10 minutes
    
    Requires: Bearer token
    """
    try:
        # Get authenticated user
        from middleware.auth_middleware import get_current_user
        user = await get_current_user(credentials)
        user_id = user["id"]
        
        logger.info(f"GET /recommendations - user={user_id}, limit={limit}, use_cache={use_cache}")
        
        # Try cache first
        if use_cache:
            cached = cache_service.get_cached_recommendations(user_id)
            if cached:
                logger.info(f"Returning {len(cached)} cached recommendations")
                return {
                    "recommendations": cached[:limit],
                    "user_id": user_id
                }
        
        # If no cache, return popular songs immediately as fallback
        # Then generate recommendations in background
        logger.info(f"No cache found, generating recommendations...")
        
        try:
            # Try to generate with timeout (increased to 5 seconds)
            import asyncio
            recommendations = await asyncio.wait_for(
                asyncio.to_thread(recommendation_engine.get_recommendations, user_id, limit),
                timeout=5.0
            )
            
            # Cache for next time (async, don't wait)
            try:
                cache_service.set_cached_recommendations(user_id, recommendations)
            except:
                pass
            
            return {
                "recommendations": recommendations,
                "user_id": user_id
            }
        except asyncio.TimeoutError:
            logger.warning(f"Recommendation generation timed out, returning popular songs")
            # Return popular songs as fallback
            popular = _get_popular_songs(limit)
            return {
                "recommendations": popular,
                "user_id": user_id
            }
    
    except Exception as e:
        logger.error(f"Error in GET /recommendations/{user_id}: {e}")
        # Return popular songs as fallback
        try:
            popular = _get_popular_songs(limit)
            return {
                "recommendations": popular,
                "user_id": user_id
            }
        except:
            raise HTTPException(status_code=500, detail="Failed to generate recommendations")

def _get_popular_songs(limit: int = 20):
    """Get popular songs as fallback"""
    try:
        url = f"{supabase.base_url}/rest/v1/songs"
        params = {
            "select": "id,title,artist,album,duration,file_url,file_hash,created_at",
            "order": "created_at.desc",
            "limit": limit
        }
        
        import requests
        response = requests.get(url, headers=supabase.headers, params=params, timeout=2)
        
        if response.status_code == 200:
            songs = response.json()
            return [
                {
                    "song": song,
                    "score": 0.5,
                    "reason": "Popular"
                }
                for song in songs
            ]
        return []
    except Exception as e:
        logger.error(f"Error getting popular songs: {e}")
        return []
