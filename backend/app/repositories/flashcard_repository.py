from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from ..models.flashcard import Flashcard


class FlashcardRepository:
    """Repository for flashcard database operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create(self, card: Flashcard) -> Flashcard:
        """Create a new flashcard"""
        self.db.add(card)
        await self.db.flush()
        await self.db.refresh(card)
        return card
    
    async def create_many(self, cards: List[Flashcard]) -> List[Flashcard]:
        """Create multiple flashcards"""
        if not cards:
            return []
        
        self.db.add_all(cards)
        await self.db.flush()
        for card in cards:
            await self.db.refresh(card)
        return cards
    
    async def get_by_id(self, card_id: str) -> Optional[Flashcard]:
        """Get flashcard by ID"""
        result = await self.db.execute(
            select(Flashcard).where(Flashcard.id == card_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_deck(
        self, deck_id: str, limit: int = 500
    ) -> List[Flashcard]:
        """Get flashcards by deck ID"""
        result = await self.db.execute(
            select(Flashcard)
            .where(Flashcard.deck_id == deck_id)
            .order_by(Flashcard.position.asc())
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_by_ids(self, card_ids: List[str]) -> List[Flashcard]:
        """Get flashcards by IDs"""
        if not card_ids:
            return []
        
        result = await self.db.execute(
            select(Flashcard).where(Flashcard.id.in_(card_ids))
        )
        return list(result.scalars().all())
    
    async def count_by_deck(self, deck_id: str) -> int:
        """Count flashcards in a deck"""
        result = await self.db.execute(
            select(func.count(Flashcard.id)).where(Flashcard.deck_id == deck_id)
        )
        return result.scalar() or 0
    
    async def update(self, card_id: str, update_data: dict) -> Optional[Flashcard]:
        """Update flashcard"""
        card = await self.get_by_id(card_id)
        if not card:
            return None
        
        for key, value in update_data.items():
            # The model stores the JSON column as `extra_data` (DB column name `metadata`).
            # Accept `metadata` as an update key from the API and map it to `extra_data`.
            if key == "metadata":
                card.extra_data = value
                continue
            if hasattr(card, key):
                setattr(card, key, value)
        
        await self.db.flush()
        await self.db.refresh(card)
        return card
    
    async def delete(self, card_id: str) -> bool:
        """Delete flashcard"""
        card = await self.get_by_id(card_id)
        if not card:
            return False
        
        await self.db.delete(card)
        await self.db.flush()
        return True
    
    async def delete_by_deck(self, deck_id: str) -> int:
        """Delete all flashcards in a deck"""
        result = await self.db.execute(
            select(Flashcard).where(Flashcard.deck_id == deck_id)
        )
        cards = result.scalars().all()
        count = len(cards)
        for card in cards:
            await self.db.delete(card)
        await self.db.flush()
        return count
    
    async def get_max_position(self, deck_id: str) -> int:
        """Get maximum position in a deck"""
        result = await self.db.execute(
            select(func.max(Flashcard.position)).where(Flashcard.deck_id == deck_id)
        )
        max_pos = result.scalar()
        return max_pos if max_pos is not None else -1

