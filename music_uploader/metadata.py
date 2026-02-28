from mutagen.mp4 import MP4
from mutagen.mp3 import MP3
from mutagen.id3 import ID3
import hashlib
import os
from logger import logger

def extract_metadata(file_path: str) -> dict:
    """Extract metadata from audio file using mutagen"""
    try:
        # Determine file type
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.m4a':
            audio = MP4(file_path)
            
            metadata = {
                "title": audio.get("\xa9nam", ["Unknown"])[0] if "\xa9nam" in audio else "Unknown",
                "artist": audio.get("\xa9ART", ["Unknown"])[0] if "\xa9ART" in audio else "Unknown",
                "album": audio.get("\xa9alb", ["Unknown"])[0] if "\xa9alb" in audio else "Unknown",
                "duration": int(audio.info.length) if hasattr(audio, 'info') else 0
            }
        
        elif ext == '.mp3':
            audio = MP3(file_path)
            
            # Try to get ID3 tags
            try:
                tags = ID3(file_path)
                metadata = {
                    "title": str(tags.get("TIT2", "Unknown")),
                    "artist": str(tags.get("TPE1", "Unknown")),
                    "album": str(tags.get("TALB", "Unknown")),
                    "duration": int(audio.info.length) if hasattr(audio, 'info') else 0
                }
            except:
                # No ID3 tags, use filename
                filename = os.path.splitext(os.path.basename(file_path))[0]
                metadata = {
                    "title": filename,
                    "artist": "Unknown",
                    "album": "Unknown",
                    "duration": int(audio.info.length) if hasattr(audio, 'info') else 0
                }
        else:
            # Unsupported format
            filename = os.path.splitext(os.path.basename(file_path))[0]
            metadata = {
                "title": filename,
                "artist": "Unknown",
                "album": "Unknown",
                "duration": 0
            }
        
        logger.info(f"Metadata extracted: {metadata['title']} by {metadata['artist']}")
        return metadata
    
    except Exception as e:
        logger.error(f"Error extracting metadata from {file_path}: {e}")
        # Fallback to filename
        filename = os.path.splitext(os.path.basename(file_path))[0]
        return {
            "title": filename,
            "artist": "Unknown",
            "album": "Unknown",
            "duration": 0
        }

def generate_file_hash(file_path: str) -> str:
    """Generate SHA256 hash of file"""
    try:
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        
        file_hash = sha256_hash.hexdigest()
        logger.info(f"File hash generated: {file_hash}")
        return file_hash
    
    except Exception as e:
        logger.error(f"Error generating hash for {file_path}: {e}")
        raise
