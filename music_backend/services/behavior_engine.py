"""
User behavior analysis and vector generation
"""
import numpy as np
from typing import Dict, List
from collections import defaultdict
from logger import logger

class BehaviorEngine:
    def __init__(self, supabase_service):
        self.supabase = supabase_service
    
    def generate_user_vector(self, user_id: str) -> Dict:
        """
        Generate behavior vector for user
        Returns: {
            'total_plays': int,
            'completion_rate': float,
            'skip_rate': float,
            'avg_listen_duration': float,
            'favorite_artists': dict,
            'vector': list
        }
        """
        try:
            # Get user listening history
            history = self.supabase.get_user_listening_history(user_id, limit=500)
            
            if not history:
                return self._empty_vector()
            
            total_plays = len(history)
            completed_count = sum(1 for h in history if h.get('completed', False))
            skip_count = sum(1 for h in history if h.get('listened_seconds', 0) < 20)
            
            completion_rate = completed_count / total_plays if total_plays > 0 else 0
            skip_rate = skip_count / total_plays if total_plays > 0 else 0
            
            # Average listen duration
            total_duration = sum(h.get('listened_seconds', 0) for h in history)
            avg_listen_duration = total_duration / total_plays if total_plays > 0 else 0
            
            # Get favorite artists (from songs)
            song_ids = [h['song_id'] for h in history]
            artist_freq = self._get_artist_frequency(song_ids)
            
            # Create normalized vector
            vector = [
                min(total_plays / 100, 1.0),  # Normalize to 0-1
                completion_rate,
                skip_rate,
                min(avg_listen_duration / 300, 1.0),  # Normalize to 5 min max
                len(artist_freq) / 50 if len(artist_freq) > 0 else 0  # Artist diversity
            ]
            
            logger.info(f"Generated behavior vector for user {user_id}: {vector}")
            
            return {
                'total_plays': total_plays,
                'completion_rate': completion_rate,
                'skip_rate': skip_rate,
                'avg_listen_duration': avg_listen_duration,
                'favorite_artists': artist_freq,
                'vector': vector
            }
        
        except Exception as e:
            logger.error(f"Error generating user vector: {e}")
            return self._empty_vector()
    
    def _get_artist_frequency(self, song_ids: List[str]) -> Dict[str, int]:
        """Get frequency of artists from song IDs"""
        artist_freq = defaultdict(int)
        
        try:
            # Get songs in batches
            for i in range(0, len(song_ids), 50):
                batch = song_ids[i:i+50]
                for song_id in batch:
                    song = self.supabase.get_song_by_id(song_id)
                    if song:
                        artist = song.get('artist', 'Unknown')
                        artist_freq[artist] += 1
        
        except Exception as e:
            logger.error(f"Error getting artist frequency: {e}")
        
        return dict(artist_freq)
    
    def _empty_vector(self) -> Dict:
        """Return empty behavior vector for new users"""
        return {
            'total_plays': 0,
            'completion_rate': 0.0,
            'skip_rate': 0.0,
            'avg_listen_duration': 0.0,
            'favorite_artists': {},
            'vector': [0.0, 0.0, 0.0, 0.0, 0.0]
        }
    
    def calculate_behavior_score(self, user_id: str, song_id: str) -> float:
        """
        Calculate behavior-based score for a song
        Legacy scoring: (plays × 1) + (completed × 3) - (early_skips × 2)
        """
        try:
            history = self.supabase.get_user_listening_history(user_id, limit=500)
            
            song_plays = [h for h in history if h['song_id'] == song_id]
            
            if not song_plays:
                return 0.0
            
            plays = len(song_plays)
            completed = sum(1 for h in song_plays if h.get('completed', False))
            early_skips = sum(1 for h in song_plays if h.get('listened_seconds', 0) < 20)
            
            score = (plays * 1) + (completed * 3) - (early_skips * 2)
            return max(score, 0.0)
        
        except Exception as e:
            logger.error(f"Error calculating behavior score: {e}")
            return 0.0
