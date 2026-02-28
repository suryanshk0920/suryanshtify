"""
Caching service for precomputed recommendations
"""
import json
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from logger import logger

class CacheService:
    def __init__(self, supabase_service):
        self.supabase = supabase_service
        self.cache_duration = timedelta(minutes=10)
        # In-memory cache for ultra-fast access
        self._memory_cache: Dict[str, tuple[List[Dict], datetime]] = {}
    
    def get_cached_recommendations(self, user_id: str) -> Optional[List[Dict]]:
        """Get cached recommendations for user"""
        # Check memory cache first (instant)
        if user_id in self._memory_cache:
            recommendations, cached_at = self._memory_cache[user_id]
            age = datetime.now() - cached_at
            if age < self.cache_duration:
                logger.info(f"Memory cache hit for user {user_id} (age: {age.seconds}s)")
                return recommendations
            else:
                # Expired, remove from memory
                del self._memory_cache[user_id]
        
        # Check database cache
        try:
            url = f"{self.supabase.base_url}/rest/v1/user_recommendations"
            params = {
                "user_id": f"eq.{user_id}",
                "select": "recommendations,created_at"
            }
            
            import requests
            response = requests.get(url, headers=self.supabase.headers, params=params, timeout=2)
            
            if response.status_code == 200:
                records = response.json()
                
                if records:
                    record = records[0]
                    created_at = datetime.fromisoformat(record['created_at'].replace('Z', '+00:00'))
                    
                    # Check if cache is still valid (10 minutes)
                    age = datetime.now(created_at.tzinfo) - created_at
                    if age < self.cache_duration:
                        recommendations = record['recommendations']
                        # Store in memory cache
                        self._memory_cache[user_id] = (recommendations, datetime.now())
                        logger.info(f"DB cache hit for user {user_id} (age: {age.seconds}s)")
                        return recommendations
                    else:
                        logger.info(f"Cache expired for user {user_id} (age: {age.seconds}s)")
            
            logger.info(f"Cache miss for user {user_id}")
            return None
        
        except Exception as e:
            logger.error(f"Error getting cached recommendations: {e}")
            return None
    
    def set_cached_recommendations(self, user_id: str, recommendations: List[Dict]) -> bool:
        """Store recommendations in cache using upsert"""
        try:
            # Store in memory cache immediately
            self._memory_cache[user_id] = (recommendations, datetime.now())
            
            # First, try to delete existing record
            delete_url = f"{self.supabase.base_url}/rest/v1/user_recommendations"
            delete_params = {"user_id": f"eq.{user_id}"}
            
            import requests
            requests.delete(delete_url, headers=self.supabase.headers, params=delete_params, timeout=2)
            
            # Then insert new record
            insert_url = f"{self.supabase.base_url}/rest/v1/user_recommendations"
            
            data = {
                "user_id": user_id,
                "recommendations": recommendations,
                "created_at": datetime.utcnow().isoformat()
            }
            
            response = requests.post(insert_url, headers=self.supabase.headers, json=data, timeout=5)
            
            if response.status_code in [200, 201]:
                logger.info(f"Cached {len(recommendations)} recommendations for user {user_id}")
                return True
            else:
                logger.warning(f"Failed to cache recommendations: {response.status_code}")
            
            return False
        
        except Exception as e:
            logger.error(f"Error caching recommendations: {e}")
            return False
    
    def invalidate_user_cache(self, user_id: str) -> bool:
        """Invalidate cache for a user"""
        try:
            # Remove from memory cache
            if user_id in self._memory_cache:
                del self._memory_cache[user_id]
            
            # Remove from database
            url = f"{self.supabase.base_url}/rest/v1/user_recommendations"
            params = {"user_id": f"eq.{user_id}"}
            
            import requests
            response = requests.delete(url, headers=self.supabase.headers, params=params)
            
            if response.status_code in [200, 204]:
                logger.info(f"Invalidated cache for user {user_id}")
                return True
            
            return False
        
        except Exception as e:
            logger.error(f"Error invalidating cache: {e}")
            return False
