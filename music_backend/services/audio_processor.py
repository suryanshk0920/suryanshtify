"""
Audio processor - Simplified version for upload processing
"""
import subprocess
import os
from logger import logger


def optimize_audio(input_path: str, output_filename: str, output_dir: str) -> str:
    """
    Convert audio to AAC 96kbps
    
    Args:
        input_path: Path to input audio file
        output_filename: Desired output filename
        output_dir: Directory to save output file
    
    Returns:
        Path to optimized file
    """
    try:
        output_path = os.path.join(output_dir, output_filename)
        
        # FFmpeg command for AAC conversion at 96kbps
        command = [
            'ffmpeg',
            '-i', input_path,
            '-c:a', 'aac',
            '-b:a', '96k',
            '-vn',  # No video
            '-y',  # Overwrite output
            output_path
        ]
        
        logger.info(f"Converting audio: {input_path} -> {output_path}")
        
        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        if result.returncode != 0:
            logger.error(f"FFmpeg error: {result.stderr}")
            raise Exception(f"Audio conversion failed: {result.stderr}")
        
        if not os.path.exists(output_path):
            raise Exception("Output file was not created")
        
        logger.info(f"Audio conversion successful: {output_path}")
        return output_path
        
    except Exception as e:
        logger.error(f"Error optimizing audio: {str(e)}")
        raise


def get_audio_duration(file_path: str) -> int:
    """
    Get audio duration in seconds using ffprobe
    
    Args:
        file_path: Path to audio file
    
    Returns:
        Duration in seconds
    """
    try:
        command = [
            'ffprobe',
            '-v', 'error',
            '-show_entries', 'format=duration',
            '-of', 'default=noprint_wrappers=1:nokey=1',
            file_path
        ]
        
        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        if result.returncode == 0 and result.stdout.strip():
            return int(float(result.stdout.strip()))
        
        return 0
        
    except Exception as e:
        logger.error(f"Error getting duration: {str(e)}")
        return 0
