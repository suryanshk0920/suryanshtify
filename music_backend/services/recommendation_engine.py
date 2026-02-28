from typing import List, Dict
from collections import defaultdict
from logger import logger

class RecommendationEngine:
    def __init__(self, supabase_service):
        self.supabase = supabase_service
    
    def calculate_song_scores(self, listening_data: List[Dict], songs_data: Dict[str, Dict]) -> Dict[str, float]:
        """
        Calculate behavior-based scores for songs
        Score = (play_count × 1) + (completed × 3) - (early_skips × 2)
        """
        song_stats = defaultdict(lambda: {"plays": 0, "completed": 0, "early_skips": 0})
        
        for record in listening_data:
            song_id = record["song_id"]
            listened_seconds = record["listened_seconds"]
            completed = record["completed"]
            
            # Get song duration
            song = songs_data.get(song_id)
            if not song:
                continue
            
            duration = song.get("duration", 0)
            
            # Count plays
            song_stats[song_id]["plays"] += 1
            
            # Count completed listens (>80% of duration)
            if completed or (duration > 0 and listened_seconds >= duration * 0.8):
                song_stats[song_id]["completed"] += 1
            
            # Count early skips (<20 seconds)
            elif listened_seconds < 20:
                song_stats[song_id]["early_skips"] += 1
        
        # Calculate scores
        scores = {}
        for song_id, stats in song_stats.items():
            score = (
                stats["plays"] * 1 +
                stats["completed"] * 3 -
                stats["early_skips"] * 2
            )
            scores[song_id] = max(score, 0)  # Don't allow negative scores
        
        return scores
    
    def get_recommendations(self, user_id: str, limit: int = 10) -> List[Dict]:
        """
        Get personalized recommendations based on listening behavior
        """
        try:
            # Get user's listening history
            listening_history = self.supabase.get_user_listening_history(user_id, limit=200)
            
            if not listening_history:
                # New user - return popular songs
                return self._get_popular_songs(limit)
            
            # Get recently played song IDs (last 20)
            recent_song_ids = list(set([
                record["song_id"] 
                for record in listening_history[:20]
            ]))
            
            # Get all songs
            all_songs_response = self.supabase.get_songs(page=1, page_size=100)
            all_songs = all_songs_response["songs"]
            
            # Create song lookup
            songs_dict = {song["id"]: song for song in all_songs}
            
            # Calculate scores
            scores = self.calculate_song_scores(listening_history, songs_dict)
            
            # Filter out recently played songs
            candidate_songs = [
                song for song in all_songs 
                if song["id"] not in recent_song_ids
            ]
            
            # Sort by score
            recommendations = []
            for song in candidate_songs:
                song_id = song["id"]
                score = scores.get(song_id, 0)
                
                # Determine reason
                if score > 5:
                    reason = "Based on your listening patterns"
                elif score > 0:
                    reason = "You might like this"
                else:
                    reason = "Discover something new"
                
                recommendations.append({
                    "song": song,
                    "score": score,
                    "reason": reason
                })
            
            # Sort by score descending
            recommendations.sort(key=lambda x: x["score"], reverse=True)
            
            # Return top N
            return recommendations[:limit]
        
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            return []
    
    def _get_popular_songs(self, limit: int = 10) -> List[Dict]:
        """Fallback: return most recent songs for new users"""
        try:
            response = self.supabase.get_songs(page=1, page_size=limit)
            return [
                {
                    "song": song,
                    "score": 0,
                    "reason": "Popular on the platform"
                }
                for song in response["songs"]
            ]
        except Exception as e:
            logger.error(f"Error fetching popular songs: {e}")
            return []
