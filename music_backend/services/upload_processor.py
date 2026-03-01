"""
Upload processor - Reuses music_uploader logic for processing uploaded songs
"""
import os
import sys
import uuid
import tempfile
import shutil
from pathlib import Path

# Add music_uploader to path to reuse existing code
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'music_uploader'))

from processor import AudioProcessor
from embedding_extractor import extract_audio_features
from logger import logger


class UploadProcessor:
    def __init__(self):
        self.processor = AudioProcessor()
        self.temp_dir = tempfile.mkdtemp(prefix="upload_")
    
    def process_upload(self, file_content: bytes, original_filename: str, metadata: dict) -> dict:
        """
        Process uploaded audio file
        
        Args:
            file_content: Raw audio file bytes
            original_filename: Original filename
            metadata: Dict with title, artist, album
        
        Returns:
            Dict with processed_file_path, embedding, duration, file_size
        """
        try:
            # Save uploaded file to temp location
            input_path = os.path.join(self.temp_dir, original_filename)
            with open(input_path, 'wb') as f:
                f.write(file_content)
            
            logger.info(f"Processing upload: {original_filename}")
            
            # Generate output filename (preserve title, convert to AAC)
            safe_title = "".join(c for c in metadata['title'] if c.isalnum() or c in (' ', '-', '_')).strip()
            output_filename = f"{safe_title}.aac"
            output_path = os.path.join(self.temp_dir, output_filename)
            
            # Convert to AAC 96kbps using existing processor
            success = self.processor.convert_to_aac(input_path, output_path)
            
            if not success:
                raise Exception("Audio conversion failed")
            
            # Extract embeddings
            logger.info(f"Extracting embeddings for: {output_filename}")
            embedding = extract_audio_features(output_path)
            
            if embedding is None or len(embedding) != 27:
                logger.warning(f"Embedding extraction failed, using zeros")
                embedding = [0.0] * 27
            
            # Get file info
            file_size = os.path.getsize(output_path)
            
            # Get duration (from processor metadata if available)
            duration = self.processor.get_duration(output_path)
            
            # Read processed file
            with open(output_path, 'rb') as f:
                processed_content = f.read()
            
            # Cleanup temp files
            os.remove(input_path)
            os.remove(output_path)
            
            logger.info(f"Processing complete: {output_filename} ({file_size} bytes, {duration}s)")
            
            return {
                "processed_content": processed_content,
                "filename": output_filename,
                "embedding": embedding,
                "duration": duration,
                "file_size": file_size
            }
            
        except Exception as e:
            logger.error(f"Processing error: {str(e)}")
            raise
    
    def cleanup(self):
        """Clean up temp directory"""
        try:
            if os.path.exists(self.temp_dir):
                shutil.rmtree(self.temp_dir)
        except Exception as e:
            logger.error(f"Cleanup error: {str(e)}")
