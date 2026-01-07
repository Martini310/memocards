from typing import Optional, Dict, Any
from datetime import datetime, timezone, date
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.progress import UserCardProgress, LearningSession
from ..repositories.progress_repository import ProgressRepository
from ..repositories.flashcard_repository import FlashcardRepository
from ..repositories.deck_repository import DeckRepository
from ..schemas.learning import ReviewGrade, DueCardResponse, CardProgressResponse
from .sm2_service import SM2Service
from ..core.config import settings


class LearningService:
    """Service for learning and spaced repetition operations"""
    
    def __init__(self, db: AsyncSession):
        self.progress_repo = ProgressRepository(db)
        self.card_repo = FlashcardRepository(db)
        self.deck_repo = DeckRepository(db)
        self.sm2_service = SM2Service()
    
    async def get_learning_session(
        self,
        user_id: str,
        deck_id: str,
        new_cards_limit: int = 10,
    ) -> Dict[str, Any]:
        """Get cards due for review in a deck.

        If there are no due cards, attempt an implicit fallback to let the user
        repeat the deck immediately: fetch progress for the deck and include
        cards with low repetition count or low ease factor (server-side thresholds).
        This avoids adding an API flag and keeps the UX frontend-simple.
        """
        deck = await self.deck_repo.get_by_id(deck_id)
        if not deck:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Deck not found",
            )
        
        # Get all cards in deck
        all_cards = await self.card_repo.get_by_deck(deck_id)
        if not all_cards:
            return {
                "deck_id": deck_id,
                "deck_title": deck.title,
                "due_cards": [],
                "total_due": 0,
                "new_cards": 0,
                "review_cards": 0,
            }
        
        card_ids = [c.id for c in all_cards]
        cards_map = {c.id: c for c in all_cards}
        
        # Get due cards (cards with progress that are due)
        due_progress = await self.progress_repo.get_due_cards(user_id, deck_id)

        # If there are no due cards at the moment, allow an implicit "repeat"
        # by selecting cards with low repetition or low ease factor so the user
        # can run the deck multiple times without a frontend flag.
        if not due_progress:
            # Server-side thresholds (configurable via settings)
            TARGET_REPETITION = settings.LEARNING_FALLBACK_TARGET_REPETITION
            TARGET_EASE_FACTOR = settings.LEARNING_FALLBACK_TARGET_EASE_FACTOR
            FALLBACK_LIMIT = settings.LEARNING_FALLBACK_LIMIT

            all_progress = await self.progress_repo.get_progress_for_deck(user_id, deck_id)
            # Select cards considered "not good yet"
            fallback = [
                p
                for p in all_progress
                if p.repetition_count < TARGET_REPETITION or p.ease_factor < TARGET_EASE_FACTOR
            ]
            # Limit fallback set to configured size
            due_progress = fallback[:FALLBACK_LIMIT]

        due_card_ids = {p.card_id for p in due_progress}
        progress_map = {p.card_id: p for p in due_progress}
        
        # Get new cards (cards without progress)
        new_card_ids = await self.progress_repo.get_new_cards(
            user_id, deck_id, card_ids
        )
        new_card_ids = new_card_ids[:new_cards_limit]  # Limit new cards
        
        # Build separate lists for review and new cards
        review_cards = []
        new_cards = []

        # Add review cards first
        for card_id in due_card_ids:
            if card_id in cards_map:
                card = cards_map[card_id]
                progress = progress_map[card_id]
                review_cards.append(
                    DueCardResponse(
                        id=card.id,
                        deck_id=card.deck_id,
                        front_content=card.front_content,
                        back_content=card.back_content,
                        image_path=card.image_path,
                        audio_path=card.audio_path,
                        metadata=card.extra_data,
                        progress=CardProgressResponse(
                            card_id=progress.card_id,
                            repetition_count=progress.repetition_count,
                            ease_factor=progress.ease_factor,
                            interval=progress.interval,
                            next_review_at=progress.next_review_at,
                            last_review_at=progress.last_review_at,
                        ),
                    )
                )

        # Add new cards
        for card_id in new_card_ids:
            if card_id in cards_map:
                card = cards_map[card_id]
                new_cards.append(
                    DueCardResponse(
                        id=card.id,
                        deck_id=card.deck_id,
                        front_content=card.front_content,
                        back_content=card.back_content,
                        image_path=card.image_path,
                        audio_path=card.audio_path,
                        metadata=card.extra_data,
                        progress=None,  # New card
                    )
                )

        combined = review_cards + new_cards

        return {
            "deck_id": deck_id,
            "deck_title": deck.title,
            "due_cards": combined,
            "total_due": len(combined),
            "new_cards": new_cards,
            "review_cards": review_cards,
        }
    
    async def review_card(
        self, user_id: str, card_id: str, grade: ReviewGrade
    ) -> UserCardProgress:
        """Process a card review using SM-2 algorithm"""
        card = await self.card_repo.get_by_id(card_id)
        if not card:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Card not found",
            )
        
        # Get or create progress
        progress = await self.progress_repo.get_or_create(
            user_id, card_id, card.deck_id
        )
        
        # Apply SM-2 algorithm
        sm2_result = self.sm2_service.calculate(
            repetition_count=progress.repetition_count,
            ease_factor=progress.ease_factor,
            interval=progress.interval,
            grade=grade.value,
        )
        
        # Update progress
        update_data = {
            "repetition_count": sm2_result["repetition_count"],
            "ease_factor": sm2_result["ease_factor"],
            "interval": sm2_result["interval"],
            "next_review_at": sm2_result["next_review_at"],
            "last_review_at": datetime.now(timezone.utc),
            "total_reviews": progress.total_reviews + 1,
            "correct_reviews": progress.correct_reviews
            + (1 if grade.value >= 3 else 0),
        }
        
        return await self.progress_repo.update(progress.id, update_data)
    
    async def get_due_count(
        self, user_id: str, deck_id: Optional[str] = None
    ) -> int:
        """Get count of cards due for review"""
        due = await self.progress_repo.get_due_cards(user_id, deck_id, limit=1000)
        return len(due)
    
    async def get_deck_stats(self, user_id: str, deck_id: str) -> Dict[str, Any]:
        """Get learning statistics for a deck"""
        stats = await self.progress_repo.get_deck_stats(user_id, deck_id)
        deck = await self.deck_repo.get_by_id(deck_id)
        
        total_cards = deck.card_count if deck else 0
        studied = stats.get("total_studied", 0)
        
        return {
            "total_cards": total_cards,
            "cards_studied": studied,
            "cards_remaining": max(0, total_cards - studied),
            "due_today": stats.get("due_today", 0),
            "total_reviews": stats.get("total_reviews", 0),
            "correct_reviews": stats.get("correct_reviews", 0),
            "accuracy": round(
                stats.get("correct_reviews", 0)
                / max(1, stats.get("total_reviews", 1))
                * 100,
                1,
            ),
        }
    
    # Session tracking
    async def start_session(
        self, user_id: str, deck_id: str
    ) -> LearningSession:
        """Start a learning session"""
        session = LearningSession(
            user_id=user_id,
            deck_id=deck_id,
            started_at=datetime.now(timezone.utc),
        )
        return await self.progress_repo.create_session(session)
    
    async def end_session(
        self,
        session_id: str,
        cards_reviewed: int,
        cards_correct: int,
        duration_seconds: int,
    ):
        """End a learning session"""
        update_data = {
            "cards_reviewed": cards_reviewed,
            "cards_correct": cards_correct,
            "duration_seconds": duration_seconds,
            "completed_at": datetime.now(timezone.utc),
        }
        await self.progress_repo.update_session(session_id, update_data)

