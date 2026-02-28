import os
from dotenv import load_dotenv

load_dotenv()

# Supabase Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")
STORAGE_BUCKET_NAME = os.getenv("STORAGE_BUCKET_NAME", "music")

# API Configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))
SIGNED_URL_EXPIRATION = int(os.getenv("SIGNED_URL_EXPIRATION", 1800))  # 30 minutes

# CORS Configuration
cors_origins_str = os.getenv("CORS_ORIGINS", "*")
if cors_origins_str == "*":
    CORS_ORIGINS = ["*"]
else:
    CORS_ORIGINS = cors_origins_str.split(",")

# Pagination
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
