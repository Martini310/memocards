from typing import Optional, List, Tuple
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.flashcard import Flashcard
from ..repositories.flashcard_repository import FlashcardRepository
from ..repositories.deck_repository import DeckRepository
from ..schemas.flashcard import FlashcardCreate, FlashcardUpdate


class FlashcardService:
    """Service for flashcard operations"""
    
    def __init__(self, db: AsyncSession):
        self.card_repo = FlashcardRepository(db)
        self.deck_repo = DeckRepository(db)
    
    async def create_card(
        self,
        deck_id: str,
        user_id: str,
        data: FlashcardCreate,
        limits: dict,
    ) -> Flashcard:
        """Create a new flashcard"""
        # Verify deck ownership
        deck = await self.deck_repo.get_by_id(deck_id)
        if not deck or deck.owner_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot add cards to this deck",
            )
        
        # Check card limit
        current_count = await self.card_repo.count_by_deck(deck_id)
        max_cards = limits.get("max_cards_per_deck", 100)
        
        if current_count >= max_cards:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Card limit reached ({max_cards} per deck)",
            )
        
        # Get position
        max_pos = await self.card_repo.get_max_position(deck_id)
        
        card = Flashcard(
            deck_id=deck_id,
            front_content=data.front_content,
            back_content=data.back_content,
            image_path=getattr(data, 'image_path', None),
            audio_path=getattr(data, 'audio_path', None),
            extra_data=data.metadata,
            position=max_pos + 1,
        )
        
        card = await self.card_repo.create(card)
        await self.deck_repo.increment_card_count(deck_id, 1)
        
        return card
    
    async def create_cards_bulk(
        self,
        deck_id: str,
        user_id: str,
        cards_data: List[FlashcardCreate],
        limits: dict,
    ) -> List[Flashcard]:
        """Create multiple flashcards"""
        # Verify deck ownership
        deck = await self.deck_repo.get_by_id(deck_id)
        if not deck or deck.owner_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot add cards to this deck",
            )
        
        # Check card limit
        current_count = await self.card_repo.count_by_deck(deck_id)
        max_cards = limits.get("max_cards_per_deck", 100)
        
        if current_count + len(cards_data) > max_cards:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Card limit would be exceeded ({max_cards} per deck)",
            )
        
        max_pos = await self.card_repo.get_max_position(deck_id)
        
        cards = []
        for i, data in enumerate(cards_data):
            card = Flashcard(
                deck_id=deck_id,
                front_content=data.front_content,
                back_content=data.back_content,
                image_path=getattr(data, 'image_path', None),
                audio_path=getattr(data, 'audio_path', None),
                extra_data=data.metadata,
                position=max_pos + 1 + i,
            )
            cards.append(card)
        
        cards = await self.card_repo.create_many(cards)
        await self.deck_repo.increment_card_count(deck_id, len(cards))
        
        return cards
    
    async def get_card(self, card_id: str) -> Flashcard:
        """Get a flashcard by ID"""
        card = await self.card_repo.get_by_id(card_id)
        if not card:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Card not found",
            )
        return card
    
    async def get_deck_cards(
        self, deck_id: str, user_id: Optional[str] = None
    ) -> Tuple[List[Flashcard], int]:
        """Get flashcards in a deck"""
        # Verify access
        deck = await self.deck_repo.get_by_id(deck_id)
        if not deck:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Deck not found",
            )
        
        if (
            not deck.is_public
            and not deck.is_official
            and deck.owner_id != user_id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied",
            )
        
        cards = await self.card_repo.get_by_deck(deck_id)
        total = await self.card_repo.count_by_deck(deck_id)
        return cards, total
    
    async def update_card(
        self, card_id: str, user_id: str, data: FlashcardUpdate
    ) -> Flashcard:
        """Update a flashcard"""
        card = await self.get_card(card_id)
        
        # Verify ownership
        deck = await self.deck_repo.get_by_id(card.deck_id)
        if not deck or deck.owner_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot modify this card",
            )
        
        update_data = data.model_dump(exclude_unset=True)
        return await self.card_repo.update(card_id, update_data)
    
    async def delete_card(self, card_id: str, user_id: str) -> bool:
        """Delete a flashcard"""
        card = await self.get_card(card_id)
        
        # Verify ownership
        deck = await self.deck_repo.get_by_id(card.deck_id)
        if not deck or deck.owner_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot delete this card",
            )
        
        result = await self.card_repo.delete(card_id)
        if result:
            await self.deck_repo.increment_card_count(card.deck_id, -1)
        return result
    
    async def update_media(
        self,
        card_id: str,
        user_id: str,
        image_path: Optional[str] = None,
        audio_path: Optional[str] = None,
    ) -> Flashcard:
        """Update card media paths"""
        card = await self.get_card(card_id)
        
        # Verify ownership
        deck = await self.deck_repo.get_by_id(card.deck_id)
        if not deck or deck.owner_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot modify this card",
            )
        
        update_data = {}
        if image_path is not None:
            update_data["image_path"] = image_path
        if audio_path is not None:
            update_data["audio_path"] = audio_path
        
        if update_data:
            return await self.card_repo.update(card_id, update_data)
        return card

