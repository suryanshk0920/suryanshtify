import requests
from typing import Optional, List, Dict
from config import SUPABASE_URL, SUPABASE_SERVICE_KEY, STORAGE_BUCKET_NAME, SIGNED_URL_EXPIRATION
from logger import logger

class SupabaseService:
    def __init__(self):
        self.base_url = SUPABASE_URL
        self.service_key = SUPABASE_SERVICE_KEY
        self.bucket_name = STORAGE_BUCKET_NAME
        self.headers = {
            "apikey": self.service_key,
            "Authorization": f"Bearer {self.service_key}",
            "Content-Type": "application/json"
        }
    
    def get_songs(self, page: int = 1, page_size: int = 20, query: Optional[str] = None) -> Dict:
        """Get paginated list of songs with optional search"""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                url = f"{self.base_url}/rest/v1/songs"
                
                # Calculate offset
                offset = (page - 1) * page_size
                
                params = {
                    "select": "*",
                    "limit": page_size,
                    "offset": offset,
                    "order": "created_at.desc"
                }
                
                # Add search filter if query provided
                if query:
                    params["or"] = f"(title.ilike.%{query}%,artist.ilike.%{query}%,album.ilike.%{query}%)"
                
                response = requests.get(url, headers=self.headers, params=params, timeout=10)
                response.raise_for_status()
                
                # Get total count
                count_params = {"select": "count", "head": "true"}
                if query:
                    count_params["or"] = params["or"]
                
                count_response = requests.get(url, headers=self.headers, params=count_params, timeout=5)
                total = int(count_response.headers.get("Content-Range", "0-0/0").split("/")[1])
                
                return {
                    "songs": response.json(),
                    "total": total,
                    "page": page,
                    "page_size": page_size
                }
            
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1}/{max_retries} failed: {e}")
                if attempt == max_retries - 1:
                    logger.error(f"Error fetching songs after {max_retries} attempts: {e}")
                    # Return empty result instead of raising
                    return {
                        "songs": [],
                        "total": 0,
                        "page": page,
                        "page_size": page_size
                    }
                import time
                time.sleep(1)  # Wait before retry
    
    def get_song_by_id(self, song_id: str) -> Optional[Dict]:
        """Get song by ID"""
        try:
            url = f"{self.base_url}/rest/v1/songs"
            params = {"id": f"eq.{song_id}", "select": "*"}
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            songs = response.json()
            return songs[0] if songs else None
        
        except Exception as e:
            logger.error(f"Error fetching song {song_id}: {e}")
            raise
    
    def generate_signed_url(self, file_path: str) -> str:
        """Generate signed URL for streaming, fallback to public URL"""
        try:
            # Try to generate signed URL
            url = f"{self.base_url}/storage/v1/object/sign/{self.bucket_name}/{file_path}"
            payload = {"expiresIn": SIGNED_URL_EXPIRATION}
            
            response = requests.post(url, headers=self.headers, json=payload)
            
            if response.status_code == 200:
                signed_path = response.json().get("signedURL")
                return f"{self.base_url}/storage/v1{signed_path}"
            else:
                # Fallback to public URL if signing fails (bucket might be public)
                logger.warning(f"Signed URL failed, using public URL: {response.text}")
                return f"{self.base_url}/storage/v1/object/public/{self.bucket_name}/{file_path}"
        
        except Exception as e:
            logger.warning(f"Error generating signed URL, using public URL: {e}")
            # Fallback to public URL
            return f"{self.base_url}/storage/v1/object/public/{self.bucket_name}/{file_path}"
    
    def create_listening_record(self, data: Dict) -> Dict:
        """Create listening history record"""
        try:
            url = f"{self.base_url}/rest/v1/listening_history"
            
            # Add Prefer header to return the created record
            headers = self.headers.copy()
            headers["Prefer"] = "return=representation"
            
            response = requests.post(url, headers=headers, json=data)
            response.raise_for_status()
            
            result = response.json()
            return result[0] if isinstance(result, list) and result else result
        
        except Exception as e:
            logger.error(f"Error creating listening record: {e}")
            raise
    
    def get_user_listening_history(self, user_id: str, limit: int = 100) -> List[Dict]:
        """Get user's listening history"""
        try:
            url = f"{self.base_url}/rest/v1/listening_history"
            params = {
                "user_id": f"eq.{user_id}",
                "select": "*",
                "order": "created_at.desc",
                "limit": limit
            }
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            return response.json()
        
        except Exception as e:
            logger.error(f"Error fetching listening history: {e}")
            raise
    
    def get_user_song_stats(self, user_id: str) -> List[Dict]:
        """Get aggregated stats per song for a user"""
        try:
            # Use RPC or direct query with aggregation
            url = f"{self.base_url}/rest/v1/listening_history"
            params = {
                "user_id": f"eq.{user_id}",
                "select": "song_id,listened_seconds,completed"
            }
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            return response.json()
        
        except Exception as e:
            logger.error(f"Error fetching user stats: {e}")
            raise
