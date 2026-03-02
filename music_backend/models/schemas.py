from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

# Song Schemas
class SongBase(BaseModel):
    title: str
    artist: str
    album: Optional[str] = None
    duration: int

class Song(SongBase):
    id: str
    file_url: str
    file_hash: str
    created_at: datetime
    album_art: Optional[str] = None
    
    class Config:
        from_attributes = True

class SongDetail(Song):
    streaming_url: str

class SongList(BaseModel):
    songs: list[Song]
    total: int
    page: int
    page_size: int

# Listening Schemas
class ListenStart(BaseModel):
    song_id: str
    started_at: datetime = Field(default_factory=datetime.utcnow)

class ListenComplete(BaseModel):
    song_id: str
    listened_seconds: int
    completed: bool

class ListeningHistory(BaseModel):
    id: str
    user_id: str
    song_id: str
    listened_seconds: int
    completed: bool
    created_at: datetime

# Recommendation Schemas
class RecommendedSong(BaseModel):
    song: Song
    score: float
    reason: str

class RecommendationList(BaseModel):
    recommendations: list[RecommendedSong]
    user_id: str
