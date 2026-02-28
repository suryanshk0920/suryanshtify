import os
from dotenv import load_dotenv

load_dotenv()

# Supabase Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")
STORAGE_BUCKET_NAME = os.getenv("STORAGE_BUCKET_NAME", "music")

# Backend Configuration
USE_EXTERNAL_BACKEND = os.getenv("USE_EXTERNAL_BACKEND", "false").lower() == "true"
BACKEND_ENDPOINT = os.getenv("BACKEND_ENDPOINT", "")

# Folder Configuration
RAW_MUSIC_FOLDER = "raw_music"
PROCESSED_MUSIC_FOLDER = "processed_music"
LOGS_FOLDER = "logs"

# Audio Configuration
TARGET_BITRATE = "96k"
MAX_ALBUM_ART_SIZE = (300, 300)

# Retry Configuration
MAX_UPLOAD_RETRIES = 3
