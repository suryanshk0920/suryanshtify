import logging
from logging.handlers import RotatingFileHandler
import os

def setup_logger():
    """Setup structured logging with rotating file handler"""
    os.makedirs("logs", exist_ok=True)
    
    logger = logging.getLogger("music_api")
    logger.setLevel(logging.INFO)
    
    # Rotating file handler (10MB max, 5 backups)
    file_handler = RotatingFileHandler(
        "logs/music_api.log",
        maxBytes=10*1024*1024,
        backupCount=5
    )
    file_handler.setLevel(logging.INFO)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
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
