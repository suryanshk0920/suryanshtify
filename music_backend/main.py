from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import songs, listening, recommendations, streaming, auth, playlists, admin, analytics
from config import CORS_ORIGINS
from logger import logger
from scheduler import start_scheduler, stop_scheduler
import os

# Create logs directory
os.makedirs("logs", exist_ok=True)

app = FastAPI(
    title="Personal Music Streaming API",
    description="REST API for music streaming with hybrid AI recommendations and authentication",
    version="3.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(analytics.router)
app.include_router(playlists.router)
app.include_router(songs.router)
app.include_router(listening.router)
app.include_router(recommendations.router)
app.include_router(streaming.router)

@app.on_event("startup")
async def startup_event():
    """Start background scheduler on app startup"""
    logger.info("Starting application...")
    start_scheduler()

@app.on_event("shutdown")
async def shutdown_event():
    """Stop background scheduler on app shutdown"""
    logger.info("Shutting down application...")
    stop_scheduler()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Personal Music Streaming API v3.0",
        "status": "running",
        "version": "3.0.0",
        "features": ["authentication", "hybrid_recommendations", "audio_embeddings", "caching"]
    }

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    from config import API_HOST, API_PORT
    
    logger.info(f"Starting API server on {API_HOST}:{API_PORT}")
    uvicorn.run(app, host=API_HOST, port=API_PORT)
