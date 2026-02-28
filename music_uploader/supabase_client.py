import requests
from config import SUPABASE_URL, SUPABASE_SERVICE_KEY, STORAGE_BUCKET_NAME
from logger import logger
import time

class SupabaseClient:
    def __init__(self):
        self.base_url = SUPABASE_URL
        self.service_key = SUPABASE_SERVICE_KEY
        self.bucket_name = STORAGE_BUCKET_NAME
        self.headers = {
            "apikey": self.service_key,
            "Authorization": f"Bearer {self.service_key}",
            "Content-Type": "application/json"
        }
    
    def check_duplicate(self, file_hash: str) -> bool:
        """Check if file hash already exists in database"""
        try:
            url = f"{self.base_url}/rest/v1/songs"
            params = {"file_hash": f"eq.{file_hash}", "select": "id"}
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            return len(response.json()) > 0
        except Exception as e:
            logger.error(f"Error checking duplicate: {e}")
            return False
    
    def upload_file(self, file_path: str, storage_path: str, max_retries: int = 3) -> str:
        """Upload file to Supabase Storage with retry logic"""
        for attempt in range(max_retries):
            try:
                # Check if file already exists in storage
                check_url = f"{self.base_url}/storage/v1/object/public/{self.bucket_name}/{storage_path}"
                check_response = requests.head(check_url)
                
                if check_response.status_code == 200:
                    logger.info(f"File already exists in storage: {storage_path}")
                    return check_url
                
                # Upload new file
                url = f"{self.base_url}/storage/v1/object/{self.bucket_name}/{storage_path}"
                
                with open(file_path, 'rb') as f:
                    file_data = f.read()
                
                upload_headers = {
                    "apikey": self.service_key,
                    "Authorization": f"Bearer {self.service_key}",
                    "Content-Type": "audio/mp4",
                    "x-upsert": "true"  # Allow overwrite if exists
                }
                
                response = requests.post(url, headers=upload_headers, data=file_data)
                
                # 400 might mean file exists, try to get public URL
                if response.status_code == 400:
                    logger.info(f"File may already exist, returning public URL: {storage_path}")
                    return check_url
                
                response.raise_for_status()
                
                # Get public URL
                public_url = f"{self.base_url}/storage/v1/object/public/{self.bucket_name}/{storage_path}"
                logger.info(f"File uploaded successfully: {storage_path}")
                return public_url
            
            except Exception as e:
                logger.warning(f"Upload attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    # Return public URL as fallback
                    public_url = f"{self.base_url}/storage/v1/object/public/{self.bucket_name}/{storage_path}"
                    logger.warning(f"Upload failed, returning public URL anyway: {public_url}")
                    return public_url
    
    def insert_song_metadata(self, metadata: dict) -> bool:
        """Insert song metadata into PostgreSQL database"""
        try:
            url = f"{self.base_url}/rest/v1/songs"
            response = requests.post(url, headers=self.headers, json=metadata)
            response.raise_for_status()
            logger.info(f"Metadata inserted for: {metadata.get('title', 'Unknown')}")
            return True
        except Exception as e:
            logger.error(f"Error inserting metadata: {e}")
            return False
