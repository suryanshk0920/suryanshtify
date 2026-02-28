"""
Background scheduler for precomputing recommendations
"""
from apscheduler.schedulers.background import BackgroundScheduler
from services.supabase_service import SupabaseService
from services.hybrid_recommendation_engine import HybridRecommendationEngine
from services.cache_service import CacheService
from logger import logger

class RecommendationScheduler:
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.supabase = SupabaseService()
        self.recommendation_engine = HybridRecommendationEngine(self.supabase)
        self.cache_service = CacheService(self.supabase)
    
    def start(self):
        """Start the scheduler"""
        # Precompute recommendations every 10 minutes
        self.scheduler.add_job(
            self.precompute_recommendations,
            'interval',
            minutes=10,
            id='precompute_recommendations'
        )
        
        self.scheduler.start()
        logger.info("Recommendation scheduler started (runs every 10 minutes)")
    
    def stop(self):
        """Stop the scheduler"""
        self.scheduler.shutdown()
        logger.info("Recommendation scheduler stopped")
    
    def precompute_recommendations(self):
        """
        Precompute recommendations for active users
        """
        try:
            logger.info("Starting recommendation precomputation...")
            
            # Get list of active users (users with listening history in last 30 days)
            url = f"{self.supabase.base_url}/rest/v1/listening_history"
            params = {
                "select": "user_id",
                "created_at": f"gte.{self._get_30_days_ago()}",
                "limit": 1000
            }
            
            import requests
            response = requests.get(url, headers=self.supabase.headers, params=params)
            
            if response.status_code == 200:
                records = response.json()
                user_ids = list(set([r['user_id'] for r in records]))
                
                logger.info(f"Precomputing for {len(user_ids)} active users")
                
                for user_id in user_ids:
                    try:
                        # Generate recommendations
                        recommendations = self.recommendation_engine.get_recommendations(user_id, limit=20)
                        
                        # Cache them
                        self.cache_service.set_cached_recommendations(user_id, recommendations)
                        
                    except Exception as e:
                        logger.error(f"Error precomputing for user {user_id}: {e}")
                
                logger.info("Recommendation precomputation completed")
        
        except Exception as e:
            logger.error(f"Error in precomputation job: {e}")
    
    def _get_30_days_ago(self):
        """Get ISO timestamp for 30 days ago"""
        from datetime import datetime, timedelta
        return (datetime.utcnow() - timedelta(days=30)).isoformat()

# Global scheduler instance
scheduler = None

def start_scheduler():
    """Start the global scheduler"""
    global scheduler
    if scheduler is None:
        scheduler = RecommendationScheduler()
        scheduler.start()

def stop_scheduler():
    """Stop the global scheduler"""
    global scheduler
    if scheduler:
        scheduler.stop()
        scheduler = None
