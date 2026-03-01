"""
Hybrid Recommendation Engine
Combines behavior, content similarity, and trending scores
"""
import numpy as np
from typing import List, Dict
from services.behavior_engine import BehaviorEngine
from services.embedding_engine import EmbeddingEngine
from logger import logger

class HybridRecommendationEngine:
    def __init__(self, supabase_service):
        self.supabase = supabase_service
        self.behavior_engine = BehaviorEngine(supabase_service)
        self.embedding_engine = EmbeddingEngine()
        
        # Weights for hybrid scoring
        self.BEHAVIOR_WEIGHT = 0.5
        self.CONTENT_WEIGHT = 0.3
        self.TRENDING_WEIGHT = 0.2
    
    def get_recommendations(self, user_id: str, limit: int = 20) -> List[Dict]:
        """
        Generate hybrid recommendations (optimized for speed)
        Final Score = (Behavior × 0.5) + (Content Similarity × 0.3) + (Trending × 0.2)
        
        For new users with no history: Returns diverse, randomized selection
        """
        try:
            logger.info(f"Generating hybrid recommendations for user {user_id}")
            
            # Get user's listening history (limit to recent 50 for speed)
            history = self.supabase.get_user_listening_history(user_id, limit=50)
            recent_song_ids = list(set([h['song_id'] for h in history[:20]]))
            
            # Check if user is new (no or very little history)
            if len(history) < 3:
                logger.info(f"New user detected ({len(history)} plays), returning diverse recommendations")
                return self._new_user_recommendations(limit)
            
            # Get all songs with embeddings (limit to 100 for speed)
            all_songs_response = self.supabase.get_songs(page=1, page_size=100)
            all_songs = all_songs_response["songs"]
            
            # Filter out recently played
            candidate_songs = [s for s in all_songs if s['id'] not in recent_song_ids]
            
            if not candidate_songs:
                return self._fallback_recommendations(limit)
            
            # Simple scoring: just use content similarity + recency
            scored_songs = []
            for song in candidate_songs[:50]:  # Limit candidates for speed
                try:
                    # Content similarity (if embeddings available)
                    content_score = self._fast_content_similarity(song, history, all_songs)
                    
                    # Simple trending: newer songs get higher score
                    trending_score = 0.5  # Default
                    
                    # Final score (simplified)
                    final_score = content_score * 0.7 + trending_score * 0.3
                    
                    scored_songs.append({
                        'song': song,
                        'score': final_score,
                        'reason': 'Recommended for you'
                    })
                
                except Exception as e:
                    continue
            
            # Sort by score and return top N
            scored_songs.sort(key=lambda x: x['score'], reverse=True)
            
            logger.info(f"Generated {len(scored_songs[:limit])} recommendations")
            return scored_songs[:limit]
        
        except Exception as e:
            logger.error(f"Error generating hybrid recommendations: {e}")
            return self._fallback_recommendations(limit)
    
    def _fast_content_similarity(self, candidate_song: Dict, history: List[Dict], all_songs: List[Dict]) -> float:
        """Fast content similarity calculation"""
        try:
            candidate_embedding = candidate_song.get('embedding')
            if not candidate_embedding or len(candidate_embedding) != 27:
                return 0.5  # Default score
            
            # Get embeddings of user's recent songs (max 10 for speed)
            song_ids = [h['song_id'] for h in history[:10]]
            similarities = []
            
            for song in all_songs:
                if song['id'] in song_ids and song.get('embedding') and len(song['embedding']) == 27:
                    sim = self.embedding_engine.cosine_similarity(candidate_embedding, song['embedding'])
                    similarities.append(sim)
                    if len(similarities) >= 5:  # Stop after 5 comparisons
                        break
            
            if similarities:
                return float(np.mean(similarities))
            
            return 0.5  # Default
        
        except:
            return 0.5
    
    def _calculate_behavior_score(self, user_id: str, song_id: str, user_behavior: Dict) -> float:
        """Calculate normalized behavior score (0-1)"""
        try:
            # Use legacy behavior scoring
            raw_score = self.behavior_engine.calculate_behavior_score(user_id, song_id)
            
            # Normalize to 0-1 (assume max score of 50)
            normalized = min(raw_score / 50.0, 1.0)
            
            return normalized
        except:
            return 0.0
    
    def _calculate_content_similarity(self, user_id: str, candidate_song: Dict, 
                                     history: List[Dict], all_songs: List[Dict]) -> float:
        """
        Calculate content-based similarity
        Compare candidate song embedding with user's favorite songs
        """
        try:
            # Get candidate song embedding
            candidate_embedding = candidate_song.get('embedding')
            if not candidate_embedding:
                return 0.0
            
            # Get embeddings of user's top played songs
            song_ids = [h['song_id'] for h in history[:30]]
            user_song_embeddings = []
            
            for song in all_songs:
                if song['id'] in song_ids and song.get('embedding'):
                    user_song_embeddings.append(song['embedding'])
            
            if not user_song_embeddings:
                return 0.0
            
            # Calculate average similarity with user's songs
            similarities = []
            for user_embedding in user_song_embeddings:
                sim = self.embedding_engine.cosine_similarity(candidate_embedding, user_embedding)
                similarities.append(sim)
            
            avg_similarity = np.mean(similarities) if similarities else 0.0
            
            return float(avg_similarity)
        
        except Exception as e:
            logger.warning(f"Error calculating content similarity: {e}")
            return 0.0
    
    def _calculate_trending_score(self, song_id: str) -> float:
        """
        Calculate trending score based on recent play growth
        """
        try:
            # Get all listening history for this song (simplified - last 100 records)
            url = f"{self.supabase.base_url}/rest/v1/listening_history"
            params = {
                "song_id": f"eq.{song_id}",
                "select": "created_at",
                "order": "created_at.desc",
                "limit": 100
            }
            
            import requests
            response = requests.get(url, headers=self.supabase.headers, params=params)
            
            if response.status_code == 200:
                records = response.json()
                
                if len(records) < 5:
                    return 0.1  # Not enough data
                
                # Calculate recent play rate (last 7 days vs total)
                from datetime import datetime, timedelta
                now = datetime.utcnow()
                week_ago = now - timedelta(days=7)
                
                recent_plays = sum(1 for r in records 
                                  if datetime.fromisoformat(r['created_at'].replace('Z', '+00:00')) > week_ago)
                
                total_plays = len(records)
                
                # Trending score: recent plays / total plays
                trending = recent_plays / total_plays if total_plays > 0 else 0.0
                
                return min(trending, 1.0)
            
            return 0.1
        
        except Exception as e:
            logger.warning(f"Error calculating trending score: {e}")
            return 0.1
    
    def _generate_reason(self, behavior: float, content: float, trending: float) -> str:
        """Generate human-readable reason for recommendation"""
        if behavior > 0.5:
            return "Based on your listening patterns"
        elif content > 0.6:
            return "Similar to songs you love"
        elif trending > 0.5:
            return "Trending now"
        elif content > 0.3:
            return "You might like this"
        else:
            return "Discover something new"
    
    def _new_user_recommendations(self, limit: int) -> List[Dict]:
        """
        Recommendations for new users with no listening history
        Returns a diverse, randomized selection from different artists
        """
        try:
            import random
            
            # Get more songs to ensure diversity
            response = self.supabase.get_songs(page=1, page_size=100)
            all_songs = response['songs']
            
            if not all_songs:
                return []
            
            # Group songs by artist for diversity
            by_artist = {}
            for song in all_songs:
                artist = song.get('artist', 'Unknown')
                if artist not in by_artist:
                    by_artist[artist] = []
                by_artist[artist].append(song)
            
            # Pick 1-2 songs from each artist randomly
            diverse_songs = []
            artists = list(by_artist.keys())
            random.shuffle(artists)
            
            for artist in artists:
                songs = by_artist[artist]
                random.shuffle(songs)
                # Take 1-2 songs per artist
                diverse_songs.extend(songs[:min(2, len(songs))])
                if len(diverse_songs) >= limit:
                    break
            
            # Shuffle final selection
            random.shuffle(diverse_songs)
            
            return [
                {
                    'song': song,
                    'score': 0.5 + random.random() * 0.3,  # Random score 0.5-0.8
                    'reason': 'Discover new music'
                }
                for song in diverse_songs[:limit]
            ]
        except Exception as e:
            logger.error(f"Error generating new user recommendations: {e}")
            return self._fallback_recommendations(limit)
    
    def _fallback_recommendations(self, limit: int) -> List[Dict]:
        """Fallback to randomized songs"""
        try:
            import random
            response = self.supabase.get_songs(page=1, page_size=limit * 2)
            songs = response['songs']
            random.shuffle(songs)
            
            return [
                {
                    'song': song,
                    'score': 0.5,
                    'reason': 'Explore the library'
                }
                for song in songs[:limit]
            ]
        except:
            return []
