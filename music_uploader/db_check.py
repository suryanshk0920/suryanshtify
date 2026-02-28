import requests
from config import USE_EXTERNAL_BACKEND, BACKEND_ENDPOINT
from supabase_client import SupabaseClient
from logger import logger

def register_song(metadata: dict) -> bool:
    """Register song either to Supabase DB or external backend"""
    if USE_EXTERNAL_BACKEND:
        return send_to_backend(metadata)
    else:
        return send_to_supabase(metadata)

def send_to_supabase(metadata: dict) -> bool:
    """Write directly to Supabase database"""
    try:
        client = SupabaseClient()
        return client.insert_song_metadata(metadata)
    except Exception as e:
        logger.error(f"Error sending to Supabase: {e}")
        return False

def send_to_backend(metadata: dict) -> bool:
    """Send POST request to external backend"""
    try:
        response = requests.post(
            f"{BACKEND_ENDPOINT}/songs",
            json=metadata,
            timeout=10
        )
        response.raise_for_status()
        logger.info(f"Metadata sent to backend: {metadata.get('title', 'Unknown')}")
        return True
    except Exception as e:
        logger.error(f"Error sending to backend: {e}")
        return False
