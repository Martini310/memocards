from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date
from enum import Enum

class ReviewGrade(int, Enum):
    """SM-2 quality grades (0-5)"""
    COMPLETE_BLACKOUT = 0  # Complete failure
    INCORRECT_REMEMBERED = 1  # Incorrect but remembered after seeing
    INCORRECT_EASY_RECALL = 2  # Incorrect but easy to recall
    CORRECT_DIFFICULT = 3  # Correct with serious difficulty
    CORRECT_HESITATION = 4  # Correct with some hesitation
    PERFECT = 5  # Perfect response

class ReviewCardRequest(BaseModel):
    card_id: str
    grade: ReviewGrade
    response_time_ms: Optional[int] = None  # For future analytics

class CardProgressResponse(BaseModel):
    card_id: str
    repetition_count: int
    ease_factor: float
    interval: int
    next_review_at: date
    last_review_at: Optional[datetime]

class DueCardResponse(BaseModel):
    id: str
    deck_id: str
    front_content: str
    back_content: str
    image_path: Optional[str]
    audio_path: Optional[str]
    metadata: dict
    progress: Optional[CardProgressResponse]

class LearningSessionResponse(BaseModel):
    deck_id: str
    deck_title: str
    due_cards: List[DueCardResponse]
    total_due: int
    new_cards: List[DueCardResponse]
    review_cards: List[DueCardResponse]

class SessionSummary(BaseModel):
    cards_reviewed: int
    cards_correct: int
    accuracy: float
    duration_seconds: int
    next_cards_due: int
