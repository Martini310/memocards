from typing import Optional, List, Tuple
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.deck import Deck
from ..models.flashcard import Flashcard
from ..repositories.deck_repository import DeckRepository
from ..repositories.flashcard_repository import FlashcardRepository
from ..schemas.deck import DeckCreate, DeckUpdate


class DeckService:
    """Service for deck operations"""
    
    def __init__(self, db: AsyncSession):
        self.deck_repo = DeckRepository(db)
        self.card_repo = FlashcardRepository(db)
    
    async def create_deck(
        self, user_id: str, data: DeckCreate, limits: dict
    ) -> Deck:
        """Create a new deck"""
        # Check user limits
        current_count = await self.deck_repo.count_user_decks(user_id)
        max_decks = limits.get("max_decks", 10)
        
        if current_count >= max_decks:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Deck limit reached ({max_decks}). Upgrade to create more decks.",
            )
        
        deck = Deck(
            owner_id=user_id,
            title=data.title,
            description=data.description,
            deck_type=data.deck_type,
            source_language=data.source_language,
            target_language=data.target_language,
            is_public=data.is_public,
        )
        
        return await self.deck_repo.create(deck)
    
    async def create_official_deck(self, data: DeckCreate) -> Deck:
        """Create an official deck (admin-only)"""
        deck = Deck(
            owner_id=None,
            title=data.title,
            description=data.description,
            deck_type=data.deck_type,
            source_language=data.source_language,
            target_language=data.target_language,
            is_official=True,
            is_public=False,
        )
        return await self.deck_repo.create(deck)
    
    async def get_deck(
        self, deck_id: str, user_id: Optional[str] = None
    ) -> Deck:
        """Get a deck by ID"""
        deck = await self.deck_repo.get_by_id(deck_id)
        if not deck:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Deck not found",
            )
        
        # Check access
        if (
            not deck.is_public
            and not deck.is_official
            and deck.owner_id != user_id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied",
            )
        
        return deck
    
    async def get_user_decks(
        self, user_id: str, limit: int = 100, skip: int = 0
    ) -> Tuple[List[Deck], int]:
        """Get decks owned by a user"""
        decks = await self.deck_repo.get_user_decks(user_id, limit, skip)
        total = await self.deck_repo.count_user_decks(user_id)
        return decks, total
    
    async def get_official_decks(self) -> List[Deck]:
        """Get official decks"""
        return await self.deck_repo.get_official_decks()
    
    async def get_public_decks(
        self, limit: int = 100, skip: int = 0, exclude_user_id: Optional[str] = None
    ) -> List[Deck]:
        """Get public decks, optionally excluding decks owned by a specific user"""
        return await self.deck_repo.get_public_decks(limit, skip, exclude_user_id)
    
    async def update_deck(
        self, deck_id: str, user_id: str, data: DeckUpdate
    ) -> Deck:
        """Update a deck"""
        deck = await self.get_deck(deck_id, user_id)
        
        if deck.owner_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot modify this deck",
            )
        
        update_data = data.model_dump(exclude_unset=True)
        return await self.deck_repo.update(deck_id, update_data)
    
    async def delete_deck(self, deck_id: str, user_id: str) -> bool:
        """Delete a deck"""
        deck = await self.get_deck(deck_id, user_id)
        
        if deck.owner_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot delete this deck",
            )
        
        # Delete all cards in the deck (cascade will handle this, but we update count)
        await self.card_repo.delete_by_deck(deck_id)
        
        return await self.deck_repo.delete(deck_id)
    
    async def copy_deck(
        self, deck_id: str, user_id: str, limits: dict
    ) -> Deck:
        """Copy an official/public deck to user's collection"""
        original = await self.get_deck(deck_id)
        
        if not original.is_official and not original.is_public:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot copy this deck",
            )
        
        # Check if user already has a copy of this specific deck
        already_has_copy = await self.deck_repo.has_user_deck_with_source(
            user_id, original.id
        )
        if already_has_copy:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You already have this deck in your collection. Please remove the existing copy first.",
            )
        
        # Check limits
        current_count = await self.deck_repo.count_user_decks(user_id)
        max_decks = limits.get("max_decks", 10)
        
        if current_count >= max_decks:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Deck limit reached ({max_decks})",
            )
        
        # Create copy
        new_deck = Deck(
            owner_id=user_id,
            title=original.title,
            description=original.description,
            deck_type=original.deck_type,
            source_language=original.source_language,
            target_language=original.target_language,
            is_official=False,
            is_public=False,
            source_deck_id=original.id,  # Track the original deck
        )
        new_deck = await self.deck_repo.create(new_deck)
        
        # Copy cards
        original_cards = await self.card_repo.get_by_deck(deck_id)
        if original_cards:
            new_cards = []
            for i, card in enumerate(original_cards):
                new_card = Flashcard(
                    deck_id=new_deck.id,
                    front_content=card.front_content,
                    back_content=card.back_content,
                    image_path=card.image_path,
                    audio_path=card.audio_path,
                    extra_data=card.extra_data,
                    position=i,
                )
                new_cards.append(new_card)
            await self.card_repo.create_many(new_cards)
            await self.deck_repo.increment_card_count(new_deck.id, len(new_cards))
            new_deck.card_count = len(new_cards)
        
        return new_deck

