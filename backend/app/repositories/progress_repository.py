from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from datetime import date, datetime

from ..models.progress import UserCardProgress, LearningSession


class ProgressRepository:
    """Repository for user card progress and learning sessions"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create(self, progress: UserCardProgress) -> UserCardProgress:
        """Create a new progress record"""
        self.db.add(progress)
        await self.db.flush()
        await self.db.refresh(progress)
        return progress
    
    async def get_or_create(
        self, user_id: str, card_id: str, deck_id: str
    ) -> UserCardProgress:
        """Get existing progress or create new"""
        progress = await self.get_by_user_card(user_id, card_id)
        if progress:
            return progress
        
        progress = UserCardProgress(
            user_id=user_id,
            card_id=card_id,
            deck_id=deck_id,
            next_review_at=date.today(),
        )
        return await self.create(progress)
    
    async def get_by_user_card(
        self, user_id: str, card_id: str
    ) -> Optional[UserCardProgress]:
        """Get progress by user and card"""
        result = await self.db.execute(
            select(UserCardProgress).where(
                and_(
                    UserCardProgress.user_id == user_id,
                    UserCardProgress.card_id == card_id,
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def get_due_cards(
        self, user_id: str, deck_id: Optional[str] = None, limit: int = 50
    ) -> List[UserCardProgress]:
        """Get cards due for review"""
        today = date.today()
        query = and_(
            UserCardProgress.user_id == user_id,
            UserCardProgress.next_review_at <= today,
        )
        
        if deck_id:
            query = and_(query, UserCardProgress.deck_id == deck_id)
        
        result = await self.db.execute(
            select(UserCardProgress).where(query).limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_new_cards(
        self, user_id: str, deck_id: str, card_ids: List[str]
    ) -> List[str]:
        """Find cards that user hasn't studied yet"""
        if not card_ids:
            return []
        
        # Get card IDs that user has progress for
        result = await self.db.execute(
            select(UserCardProgress.card_id).where(
                and_(
                    UserCardProgress.user_id == user_id,
                    UserCardProgress.card_id.in_(card_ids),
                )
            )
        )
        existing_card_ids = set(result.scalars().all())
        
        # Return card IDs that don't have progress
        return [cid for cid in card_ids if cid not in existing_card_ids]

    async def get_progress_for_deck(
        self, user_id: str, deck_id: str, limit: int = 50
    ) -> List[UserCardProgress]:
        """Get all progress records for a user and deck (useful for forced repeats)

        Returns progress ordered by next_review_at ascending (older first)
        """
        query = and_(
            UserCardProgress.user_id == user_id,
            UserCardProgress.deck_id == deck_id,
        )

        result = await self.db.execute(
            select(UserCardProgress).where(query).order_by(UserCardProgress.next_review_at.asc()).limit(limit)
        )
        return list(result.scalars().all())
    
    async def update(
        self, progress_id: str, update_data: dict
    ) -> Optional[UserCardProgress]:
        """Update progress"""
        progress = await self.db.get(UserCardProgress, progress_id)
        if not progress:
            return None
        
        for key, value in update_data.items():
            if hasattr(progress, key):
                setattr(progress, key, value)
        
        await self.db.flush()
        await self.db.refresh(progress)
        return progress
    
    async def get_deck_stats(self, user_id: str, deck_id: str) -> dict:
        """Get learning statistics for a deck"""
        today = date.today()
        
        # Get all progress for this user and deck
        result = await self.db.execute(
            select(UserCardProgress).where(
                and_(
                    UserCardProgress.user_id == user_id,
                    UserCardProgress.deck_id == deck_id,
                )
            )
        )
        all_progress = list(result.scalars().all())
        
        if not all_progress:
            return {
                "total_studied": 0,
                "total_reviews": 0,
                "correct_reviews": 0,
                "due_today": 0,
            }
        
        total_studied = len(all_progress)
        total_reviews = sum(p.total_reviews for p in all_progress)
        correct_reviews = sum(p.correct_reviews for p in all_progress)
        due_today = sum(1 for p in all_progress if p.next_review_at <= today)
        
        return {
            "total_studied": total_studied,
            "total_reviews": total_reviews,
            "correct_reviews": correct_reviews,
            "due_today": due_today,
        }
    
    # Session management
    async def create_session(self, session: LearningSession) -> LearningSession:
        """Create a learning session"""
        self.db.add(session)
        await self.db.flush()
        await self.db.refresh(session)
        return session
    
    async def update_session(self, session_id: str, update_data: dict):
        """Update a learning session"""
        session = await self.db.get(LearningSession, session_id)
        if not session:
            return
        
        for key, value in update_data.items():
            if hasattr(session, key):
                setattr(session, key, value)
        
        await self.db.flush()

