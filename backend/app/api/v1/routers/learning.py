from fastapi import APIRouter, Depends, Query
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from ....schemas.learning import (
    ReviewCardRequest,
    LearningSessionResponse,
    CardProgressResponse,
)
from ....services.learning_service import LearningService
from ....core.dependencies import get_current_user
from ....models.user import User
from ....db.session import get_db

router = APIRouter(prefix="/learning", tags=["Learning"])


@router.get("/session/{deck_id}", response_model=LearningSessionResponse)
async def get_learning_session(
    deck_id: str,
    new_cards_limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get cards due for review in a deck"""
    learning_service = LearningService(db)
    session = await learning_service.get_learning_session(
        current_user.id, deck_id, new_cards_limit
    )
    return LearningSessionResponse(**session)


@router.post("/review", response_model=CardProgressResponse)
async def review_card(
    data: ReviewCardRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Submit a card review with SM-2 grading"""
    learning_service = LearningService(db)
    progress = await learning_service.review_card(
        current_user.id, data.card_id, data.grade
    )
    return CardProgressResponse(
        card_id=progress.card_id,
        repetition_count=progress.repetition_count,
        ease_factor=progress.ease_factor,
        interval=progress.interval,
        next_review_at=progress.next_review_at,
        last_review_at=progress.last_review_at,
    )


@router.get("/due-count")
async def get_due_count(
    deck_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get count of cards due for review"""
    learning_service = LearningService(db)
    count = await learning_service.get_due_count(current_user.id, deck_id)
    return {"due_count": count}


@router.get("/stats/{deck_id}")
async def get_deck_stats(
    deck_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get learning statistics for a deck"""
    learning_service = LearningService(db)
    stats = await learning_service.get_deck_stats(current_user.id, deck_id)
    return stats


@router.get("/stats")
async def get_all_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get overall learning statistics"""
    learning_service = LearningService(db)
    # Get due count across all decks
    due_count = await learning_service.get_due_count(current_user.id)
    return {"total_due": due_count, "user_id": current_user.id}
