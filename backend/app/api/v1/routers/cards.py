from fastapi import APIRouter, Depends
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession

from ....schemas.flashcard import (
    FlashcardCreate,
    FlashcardUpdate,
    FlashcardResponse,
    FlashcardListResponse,
    BulkFlashcardCreate,
)
from ....services.flashcard_service import FlashcardService
from ....core.dependencies import get_current_user, get_optional_user
from ....models.user import User
from ....db.session import get_db

router = APIRouter(prefix="/cards", tags=["Flashcards"])


@router.post("/deck/{deck_id}", response_model=FlashcardResponse, status_code=201)
async def create_card(
    deck_id: str,
    data: FlashcardCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new flashcard in a deck"""
    card_service = FlashcardService(db)
    card = await card_service.create_card(
        deck_id, current_user.id, data, current_user.limits
    )
    return FlashcardResponse(
        id=card.id,
        deck_id=card.deck_id,
        front_content=card.front_content,
        back_content=card.back_content,
        image_path=card.image_path,
        audio_path=card.audio_path,
        metadata=(card.extra_data if isinstance(card.extra_data, dict) else {}),
        position=card.position,
        created_at=card.created_at,
        updated_at=card.updated_at,
    )


@router.post("/deck/{deck_id}/bulk", response_model=List[FlashcardResponse], status_code=201)
async def create_cards_bulk(
    deck_id: str,
    data: BulkFlashcardCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create multiple flashcards in a deck"""
    card_service = FlashcardService(db)
    cards = await card_service.create_cards_bulk(
        deck_id, current_user.id, data.cards, current_user.limits
    )
    return [
        FlashcardResponse(
            id=c.id,
            deck_id=c.deck_id,
            front_content=c.front_content,
            back_content=c.back_content,
            image_path=c.image_path,
            audio_path=c.audio_path,
            metadata=(c.extra_data if isinstance(c.extra_data, dict) else {}),
            position=c.position,
            created_at=c.created_at,
            updated_at=c.updated_at,
        )
        for c in cards
    ]


@router.get("/deck/{deck_id}", response_model=FlashcardListResponse)
async def get_deck_cards(
    deck_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """Get all cards in a deck"""
    card_service = FlashcardService(db)
    user_id = current_user.id if current_user else None
    cards, total = await card_service.get_deck_cards(deck_id, user_id)
    return FlashcardListResponse(
        cards=[
            FlashcardResponse(
                id=c.id,
                deck_id=c.deck_id,
                front_content=c.front_content,
                back_content=c.back_content,
                image_path=c.image_path,
                audio_path=c.audio_path,
                metadata=c.extra_data,
                position=c.position,
                created_at=c.created_at,
                updated_at=c.updated_at,
            )
            for c in cards
        ],
        total=total,
    )


@router.get("/{card_id}", response_model=FlashcardResponse)
async def get_card(card_id: str, db: AsyncSession = Depends(get_db)):
    """Get a specific card"""
    card_service = FlashcardService(db)
    card = await card_service.get_card(card_id)
    return FlashcardResponse(
        id=card.id,
        deck_id=card.deck_id,
        front_content=card.front_content,
        back_content=card.back_content,
        image_path=card.image_path,
        audio_path=card.audio_path,
        metadata=(card.extra_data if isinstance(card.extra_data, dict) else {}),
        position=card.position,
        created_at=card.created_at,
        updated_at=card.updated_at,
    )


@router.put("/{card_id}", response_model=FlashcardResponse)
async def update_card(
    card_id: str,
    data: FlashcardUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a flashcard"""
    card_service = FlashcardService(db)
    card = await card_service.update_card(card_id, current_user.id, data)
    return FlashcardResponse(
        id=card.id,
        deck_id=card.deck_id,
        front_content=card.front_content,
        back_content=card.back_content,
        image_path=card.image_path,
        audio_path=card.audio_path,
        metadata=(card.extra_data if isinstance(card.extra_data, dict) else {}),
        position=card.position,
        created_at=card.created_at,
        updated_at=card.updated_at,
    )


@router.delete("/{card_id}")
async def delete_card(
    card_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a flashcard"""
    card_service = FlashcardService(db)
    await card_service.delete_card(card_id, current_user.id)
    return {"message": "Card deleted successfully"}
