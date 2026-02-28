import logging
from logging.handlers import RotatingFileHandler
import os
from config import LOGS_FOLDER

def setup_logger():
    """Setup structured logging with rotating file handler"""
    os.makedirs(LOGS_FOLDER, exist_ok=True)
    
    logger = logging.getLogger("music_uploader")
    logger.setLevel(logging.INFO)
    
    # Rotating file handler (10MB max, 5 backups) with UTF-8 encoding
    file_handler = RotatingFileHandler(
        os.path.join(LOGS_FOLDER, "music_uploader.log"),
        maxBytes=10*1024*1024,
        backupCount=5,
        encoding='utf-8'  # Fix Unicode errors
    )
    file_handler.setLevel(logging.INFO)
    
    # Console handler with UTF-8 encoding
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.stream.reconfigure(encoding='utf-8')  # Fix console Unicode errors
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logger()
