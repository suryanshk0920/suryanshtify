import time
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from config import RAW_MUSIC_FOLDER, MAX_UPLOAD_RETRIES
from logger import logger
from processor import optimize_audio
from metadata import extract_metadata, generate_file_hash
from embedding_extractor import extract_audio_embedding
from supabase_client import SupabaseClient
from db_check import register_song

class MusicFileHandler(FileSystemEventHandler):
    def __init__(self):
        self.supabase_client = SupabaseClient()
        self.processing_files = set()
    
    def on_created(self, event):
        if event.is_directory:
            return
        
        if not event.src_path.lower().endswith('.mp3'):
            return
        
        # Wait for file to be fully written
        self.wait_for_file_completion(event.src_path)
        
        # Process the file
        self.process_music_file(event.src_path)
    
    def wait_for_file_completion(self, file_path: str, timeout: int = 30):
        """Wait until file is fully written"""
        logger.info(f"File detected: {file_path}")
        start_time = time.time()
        last_size = -1
        
        while time.time() - start_time < timeout:
            try:
                current_size = os.path.getsize(file_path)
                if current_size == last_size and current_size > 0:
                    time.sleep(1)  # Extra wait to ensure completion
                    logger.info(f"File copy completed: {file_path}")
                    return
                last_size = current_size
                time.sleep(0.5)
            except OSError:
                time.sleep(0.5)
        
        logger.warning(f"Timeout waiting for file completion: {file_path}")
    
    def process_music_file(self, file_path: str):
        """Main processing pipeline"""
        if file_path in self.processing_files:
            return
        
        self.processing_files.add(file_path)
        
        try:
            filename = os.path.basename(file_path)
            logger.info(f"Processing started: {filename}")
            
            # Step 1: Extract metadata from ORIGINAL MP3 file (before conversion)
            metadata_dict = extract_metadata(file_path)
            logger.info(f"Metadata extracted: {metadata_dict['title']} by {metadata_dict['artist']}")
            
            # Step 2: Optimize audio FIRST (before checking duplicates)
            output_filename = os.path.splitext(filename)[0] + ".m4a"
            optimized_path = optimize_audio(file_path, output_filename)
            logger.info(f"File optimized: {optimized_path}")
            
            # Step 3: Generate hash from optimized file
            file_hash = generate_file_hash(optimized_path)
            logger.info(f"File hash generated: {file_hash}")
            
            # Step 4: Check for duplicates BEFORE extracting embedding
            if self.supabase_client.check_duplicate(file_hash):
                logger.info(f"Duplicate skipped: {filename} (hash: {file_hash})")
                os.remove(optimized_path)
                self.processing_files.remove(file_path)
                return
            
            # Step 5: Extract audio embedding from original file
            embedding = extract_audio_embedding(file_path)
            
            # Step 6: Upload to Supabase Storage
            storage_path = f"songs/{file_hash}.m4a"
            file_url = self.supabase_client.upload_file(
                optimized_path,
                storage_path,
                MAX_UPLOAD_RETRIES
            )
            logger.info(f"Upload success: {file_url}")
            
            # Step 7: Register in database with embedding
            full_metadata = {
                "title": metadata_dict["title"],
                "artist": metadata_dict["artist"],
                "album": metadata_dict["album"],
                "duration": metadata_dict["duration"],
                "file_url": file_url,
                "file_hash": file_hash,
                "embedding": embedding
            }
            
            register_song(full_metadata)
            
            logger.info(f"Processing completed: {filename}")
        
        except Exception as e:
            logger.error(f"Processing failed for {file_path}: {e}")
        
        finally:
            self.processing_files.discard(file_path)

def process_existing_files(event_handler):
    """Process any existing MP3 files in the folder on startup"""
    try:
        existing_files = [
            f for f in os.listdir(RAW_MUSIC_FOLDER)
            if f.lower().endswith('.mp3') and os.path.isfile(os.path.join(RAW_MUSIC_FOLDER, f))
        ]
        
        if existing_files:
            logger.info(f"Found {len(existing_files)} existing MP3 file(s) to process")
            for filename in existing_files:
                file_path = os.path.join(RAW_MUSIC_FOLDER, filename)
                logger.info(f"Processing existing file: {filename}")
                event_handler.process_music_file(file_path)
        else:
            logger.info("No existing MP3 files found")
    
    except Exception as e:
        logger.error(f"Error processing existing files: {e}")

def start_watcher():
    """Start the folder monitoring service"""
    os.makedirs(RAW_MUSIC_FOLDER, exist_ok=True)
    
    event_handler = MusicFileHandler()
    
    # Process existing files first
    logger.info("Scanning for existing files...")
    process_existing_files(event_handler)
    
    # Start watching for new files
    observer = Observer()
    observer.schedule(event_handler, RAW_MUSIC_FOLDER, recursive=False)
    observer.start()
    
    logger.info(f"Watching folder: {RAW_MUSIC_FOLDER}")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        logger.info("Watcher stopped")
    
    observer.join()

if __name__ == "__main__":
    start_watcher()
