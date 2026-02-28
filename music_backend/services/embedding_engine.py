"""
Audio feature embedding extraction using librosa
"""
import librosa
import numpy as np
from typing import List
from logger import logger

class EmbeddingEngine:
    def __init__(self):
        self.target_sr = 22050  # Standard sample rate
        self.n_mfcc = 13
    
    def extract_features(self, audio_path: str) -> List[float]:
        """
        Extract audio features and create embedding vector
        Returns normalized feature vector
        """
        try:
            # Load audio file
            y, sr = librosa.load(audio_path, sr=self.target_sr, duration=30)  # First 30 seconds
            
            # Extract features
            tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
            
            # Spectral features
            spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
            spectral_centroid = np.mean(spectral_centroids)
            
            # Zero crossing rate
            zcr = librosa.feature.zero_crossing_rate(y)[0]
            zcr_mean = np.mean(zcr)
            
            # MFCC features (13 coefficients)
            mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=self.n_mfcc)
            mfcc_means = np.mean(mfccs, axis=1)
            
            # Chroma features
            chroma = librosa.feature.chroma_stft(y=y, sr=sr)
            chroma_means = np.mean(chroma, axis=1)
            
            # Combine all features into single vector
            features = np.concatenate([
                [tempo],
                [spectral_centroid],
                [zcr_mean],
                mfcc_means,
                chroma_means
            ])
            
            # Normalize features
            features = self._normalize(features)
            
            logger.info(f"Extracted {len(features)} features from {audio_path}")
            return features.tolist()
        
        except Exception as e:
            logger.error(f"Error extracting features from {audio_path}: {e}")
            # Return zero vector on error
            return [0.0] * (1 + 1 + 1 + self.n_mfcc + 12)
    
    def _normalize(self, features: np.ndarray) -> np.ndarray:
        """Normalize features to [0, 1] range"""
        # Use min-max normalization
        min_val = np.min(features)
        max_val = np.max(features)
        
        if max_val - min_val == 0:
            return features
        
        return (features - min_val) / (max_val - min_val)
    
    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        try:
            v1 = np.array(vec1)
            v2 = np.array(vec2)
            
            dot_product = np.dot(v1, v2)
            norm1 = np.linalg.norm(v1)
            norm2 = np.linalg.norm(v2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            return float(dot_product / (norm1 * norm2))
        
        except Exception as e:
            logger.error(f"Error calculating cosine similarity: {e}")
            return 0.0
