from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from ..models.deck import DeckType

class DeckCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    deck_type: DeckType = DeckType.CUSTOM
    source_language: Optional[str] = None
    target_language: Optional[str] = None
    is_public: bool = False

class DeckUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    deck_type: Optional[DeckType] = None
    source_language: Optional[str] = None
    target_language: Optional[str] = None
    is_public: Optional[bool] = None

class DeckResponse(BaseModel):
    id: str
    owner_id: Optional[str]
    title: str
    description: Optional[str]
    deck_type: DeckType
    source_language: Optional[str]
    target_language: Optional[str]
    is_official: bool
    is_public: bool
    card_count: int
    created_at: datetime
    updated_at: datetime

class DeckListResponse(BaseModel):
    decks: List[DeckResponse]
    total: int
