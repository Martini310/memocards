from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from sqlalchemy.orm import selectinload

from ..models.deck import Deck
from ..models.user import User


class DeckRepository:
    """Repository for deck database operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create(self, deck: Deck) -> Deck:
        """Create a new deck"""
        self.db.add(deck)
        await self.db.flush()
        await self.db.refresh(deck)
        return deck
    
    async def get_by_id(self, deck_id: str) -> Optional[Deck]:
        """Get deck by ID"""
        result = await self.db.execute(
            select(Deck).where(Deck.id == deck_id)
        )
        return result.scalar_one_or_none()
    
    async def get_user_decks(
        self, user_id: str, limit: int = 100, skip: int = 0
    ) -> List[Deck]:
        """Get decks owned by a user"""
        result = await self.db.execute(
            select(Deck)
            .where(Deck.owner_id == user_id)
            .order_by(Deck.updated_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def count_user_decks(self, user_id: str) -> int:
        """Count decks owned by a user"""
        result = await self.db.execute(
            select(func.count(Deck.id)).where(Deck.owner_id == user_id)
        )
        return result.scalar() or 0
    
    async def get_official_decks(self, limit: int = 100) -> List[Deck]:
        """Get official decks"""
        result = await self.db.execute(
            select(Deck)
            .where(Deck.is_official == True)
            .order_by(Deck.title.asc())
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_public_decks(
        self, limit: int = 100, skip: int = 0, exclude_user_id: Optional[str] = None
    ) -> List[Deck]:
        """Get public (non-official) decks, optionally excluding decks owned by a specific user"""
        conditions = [
            Deck.is_public == True,
            Deck.is_official == False
        ]
        
        if exclude_user_id:
            conditions.append(Deck.owner_id != exclude_user_id)
        
        result = await self.db.execute(
            select(Deck)
            .where(and_(*conditions))
            .order_by(Deck.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def update(self, deck_id: str, update_data: dict) -> Optional[Deck]:
        """Update deck"""
        deck = await self.get_by_id(deck_id)
        if not deck:
            return None
        
        for key, value in update_data.items():
            if hasattr(deck, key):
                setattr(deck, key, value)
        
        await self.db.flush()
        await self.db.refresh(deck)
        return deck
    
    async def delete(self, deck_id: str) -> bool:
        """Delete deck"""
        deck = await self.get_by_id(deck_id)
        if not deck:
            return False
        
        await self.db.delete(deck)
        await self.db.flush()
        return True
    
    async def increment_card_count(self, deck_id: str, delta: int = 1):
        """Increment card count for a deck"""
        deck = await self.get_by_id(deck_id)
        if deck:
            deck.card_count += delta
            await self.db.flush()
    
    async def has_user_deck_with_source(
        self, user_id: str, source_deck_id: str
    ) -> bool:
        """Check if user already has a deck copied from the given source deck"""
        result = await self.db.execute(
            select(func.count(Deck.id))
            .where(
                and_(
                    Deck.owner_id == user_id,
                    Deck.source_deck_id == source_deck_id
                )
            )
        )
        count = result.scalar() or 0
        return count > 0

