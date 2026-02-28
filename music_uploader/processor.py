import subprocess
import os
from PIL import Image
from mutagen.mp4 import MP4
from config import PROCESSED_MUSIC_FOLDER, TARGET_BITRATE, MAX_ALBUM_ART_SIZE
from logger import logger

def optimize_audio(input_path: str, output_filename: str) -> str:
    """Convert MP3 to AAC and optimize"""
    os.makedirs(PROCESSED_MUSIC_FOLDER, exist_ok=True)
    output_path = os.path.join(PROCESSED_MUSIC_FOLDER, output_filename)
    
    try:
        # Extract and resize album art first
        album_art_path = extract_and_resize_album_art(input_path)
        
        # Convert to AAC with ffmpeg - KEEP metadata
        cmd = [
            "ffmpeg",
            "-i", input_path,
            "-c:a", "aac",
            "-b:a", TARGET_BITRATE,
            "-map_metadata", "0",  # Keep metadata from input
            "-vn",  # No video/album art in audio stream
            "-movflags", "+faststart",  # Enable streaming optimization
            "-y",
            output_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        
        # Add resized album art back if it exists
        if album_art_path and os.path.exists(album_art_path):
            add_album_art(output_path, album_art_path)
            os.remove(album_art_path)  # Clean up temp file
        
        file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
        logger.info(f"Audio optimized: {output_filename} ({file_size_mb:.2f} MB)")
        return output_path
    
    except subprocess.CalledProcessError as e:
        logger.error(f"FFmpeg error: {e.stderr}")
        raise
    except Exception as e:
        logger.error(f"Error optimizing audio: {e}")
        raise

def extract_and_resize_album_art(input_path: str) -> str:
    """Extract album art and resize to max 300x300"""
    try:
        temp_art_path = os.path.join(PROCESSED_MUSIC_FOLDER, "temp_art.jpg")
        
        # Extract album art using ffmpeg
        cmd = [
            "ffmpeg",
            "-i", input_path,
            "-an",  # No audio
            "-vcodec", "copy",
            "-y",
            temp_art_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if os.path.exists(temp_art_path):
            # Resize image
            img = Image.open(temp_art_path)
            img.thumbnail(MAX_ALBUM_ART_SIZE, Image.Resampling.LANCZOS)
            img.save(temp_art_path, "JPEG", quality=85)
            logger.info("Album art extracted and resized")
            return temp_art_path
        
        return None
    
    except Exception as e:
        logger.warning(f"Could not extract/resize album art: {e}")
        return None

def add_album_art(audio_path: str, image_path: str):
    """Add album art to M4A file"""
    try:
        audio = MP4(audio_path)
        with open(image_path, 'rb') as f:
            audio['covr'] = [MP4Cover(f.read(), imageformat=MP4Cover.FORMAT_JPEG)]
        audio.save()
        logger.info("Album art added to audio file")
    except Exception as e:
        logger.warning(f"Could not add album art: {e}")

# Import MP4Cover after defining functions
try:
    from mutagen.mp4 import MP4Cover
except ImportError:
    logger.warning("MP4Cover not available")
