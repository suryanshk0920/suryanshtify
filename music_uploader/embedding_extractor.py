import librosa
import numpy as np
from logger import logger

def extract_audio_embedding(file_path: str) -> list:
    """
    Extract audio features and create embedding vector
    Returns list of 27 features
    """
    try:
        # Load audio (first 30 seconds)
        y, sr = librosa.load(file_path, sr=22050, duration=30)
        
        # Extract features
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        spectral_centroid_mean = np.mean(spectral_centroids)
        spectral_centroid_std = np.std(spectral_centroids)
        
        spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
        spectral_rolloff_mean = np.mean(spectral_rolloff)
        spectral_rolloff_std = np.std(spectral_rolloff)
        
        zcr = librosa.feature.zero_crossing_rate(y)[0]
        zcr_mean = np.mean(zcr)
        zcr_std = np.std(zcr)
        
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        mfcc_means = np.mean(mfccs, axis=1)  # 13 features
        
        chroma = librosa.feature.chroma_stft(y=y, sr=sr)
        chroma_means = np.mean(chroma, axis=1)  # 12 features
        
        # Reduce chroma to 7 features using simple averaging
        chroma_reduced = np.array([
            np.mean(chroma_means[0:2]),
            np.mean(chroma_means[2:4]),
            np.mean(chroma_means[4:6]),
            np.mean(chroma_means[6:8]),
            np.mean(chroma_means[8:10]),
            np.mean(chroma_means[10:11]),
            np.mean(chroma_means[11:12])
        ])
        
        # Combine features - total 27 dimensions
        # 1 (tempo) + 2 (spectral_centroid) + 2 (spectral_rolloff) + 2 (zcr) + 13 (mfcc) + 7 (chroma) = 27
        features = np.concatenate([
            [tempo],  # 1
            [spectral_centroid_mean, spectral_centroid_std],  # 2
            [spectral_rolloff_mean, spectral_rolloff_std],  # 2
            [zcr_mean, zcr_std],  # 2
            mfcc_means,  # 13
            chroma_reduced  # 7
        ])
        
        # Normalize
        min_val = np.min(features)
        max_val = np.max(features)
        
        if max_val - min_val != 0:
            features = (features - min_val) / (max_val - min_val)
        
        logger.info(f"Extracted embedding with {len(features)} features")
        return features.tolist()
    
    except Exception as e:
        logger.error(f"Error extracting embedding: {e}")
        return [0.0] * 27  # Return zero vector on error
