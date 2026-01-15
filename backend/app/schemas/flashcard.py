from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime

class FlashcardCreate(BaseModel):
    front_content: str = Field(min_length=1, max_length=5000)
    back_content: str = Field(min_length=1, max_length=5000)
    image_path: Optional[str] = Field(None, max_length=500)
    audio_path: Optional[str] = Field(None, max_length=500)
    metadata: Dict[str, Any] = Field(default_factory=dict)

class FlashcardUpdate(BaseModel):
    front_content: Optional[str] = Field(None, min_length=1, max_length=5000)
    back_content: Optional[str] = Field(None, min_length=1, max_length=5000)
    image_path: Optional[str] = Field(None, max_length=500)
    audio_path: Optional[str] = Field(None, max_length=500)
    metadata: Optional[Dict[str, Any]] = None

class FlashcardResponse(BaseModel):
    id: str
    deck_id: str
    front_content: str
    back_content: str
    image_path: Optional[str]
    audio_path: Optional[str]
    metadata: Dict[str, Any]
    position: int
    created_at: datetime
    updated_at: datetime

class FlashcardListResponse(BaseModel):
    cards: List[FlashcardResponse]
    total: int

class BulkFlashcardCreate(BaseModel):
    cards: List[FlashcardCreate]
