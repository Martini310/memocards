from fastapi import APIRouter, Depends, Query
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from ....schemas.deck import DeckCreate, DeckUpdate, DeckResponse, DeckListResponse
from ....services.deck_service import DeckService
from ....core.dependencies import get_current_user, get_optional_user
from ....models.user import User
from ....db.session import get_db

router = APIRouter(prefix="/decks", tags=["Decks"])


@router.post("", response_model=DeckResponse, status_code=201)
async def create_deck(
    data: DeckCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new deck"""
    deck_service = DeckService(db)
    deck = await deck_service.create_deck(
        current_user.id, data, current_user.limits
    )
    return DeckResponse(
        id=deck.id,
        owner_id=deck.owner_id,
        title=deck.title,
        description=deck.description,
        deck_type=deck.deck_type,
        source_language=deck.source_language,
        target_language=deck.target_language,
        is_official=deck.is_official,
        is_public=deck.is_public,
        card_count=deck.card_count,
        created_at=deck.created_at,
        updated_at=deck.updated_at,
    )


@router.get("", response_model=DeckListResponse)
async def get_my_decks(
    limit: int = Query(100, ge=1, le=500),
    skip: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get current user's decks"""
    deck_service = DeckService(db)
    decks, total = await deck_service.get_user_decks(
        current_user.id, limit, skip
    )
    return DeckListResponse(
        decks=[
            DeckResponse(
                id=d.id,
                owner_id=d.owner_id,
                title=d.title,
                description=d.description,
                deck_type=d.deck_type,
                source_language=d.source_language,
                target_language=d.target_language,
                is_official=d.is_official,
                is_public=d.is_public,
                card_count=d.card_count,
                created_at=d.created_at,
                updated_at=d.updated_at,
            )
            for d in decks
        ],
        total=total,
    )

@router.post("/official", response_model=DeckResponse, status_code=201)
async def create_official_deck(
    data: DeckCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new official deck (admin only)"""
    if getattr(current_user, "role", None) != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
    deck_service = DeckService(db)
    deck = await deck_service.create_official_deck(data)
    return DeckResponse(
        id=deck.id,
        owner_id=deck.owner_id,
        title=deck.title,
        description=deck.description,
        deck_type=deck.deck_type,
        source_language=deck.source_language,
        target_language=deck.target_language,
        is_official=deck.is_official,
        is_public=deck.is_public,
        card_count=deck.card_count,
        created_at=deck.created_at,
        updated_at=deck.updated_at,
    )


@router.get("/official", response_model=List[DeckResponse])
async def get_official_decks(db: AsyncSession = Depends(get_db)):
    """Get official/predefined decks"""
    deck_service = DeckService(db)
    decks = await deck_service.get_official_decks()
    return [
        DeckResponse(
            id=d.id,
            owner_id=d.owner_id,
            title=d.title,
            description=d.description,
            deck_type=d.deck_type,
            source_language=d.source_language,
            target_language=d.target_language,
            is_official=d.is_official,
            is_public=d.is_public,
            card_count=d.card_count,
            created_at=d.created_at,
            updated_at=d.updated_at,
        )
        for d in decks
    ]


@router.get("/public", response_model=List[DeckResponse])
async def get_public_decks(
    limit: int = Query(100, ge=1, le=500),
    skip: int = Query(0, ge=0),
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """Get public community decks (excluding current user's decks)"""
    deck_service = DeckService(db)
    exclude_user_id = current_user.id if current_user else None
    decks = await deck_service.get_public_decks(limit, skip, exclude_user_id)
    return [
        DeckResponse(
            id=d.id,
            owner_id=d.owner_id,
            title=d.title,
            description=d.description,
            deck_type=d.deck_type,
            source_language=d.source_language,
            target_language=d.target_language,
            is_official=d.is_official,
            is_public=d.is_public,
            card_count=d.card_count,
            created_at=d.created_at,
            updated_at=d.updated_at,
        )
        for d in decks
    ]


@router.get("/{deck_id}", response_model=DeckResponse)
async def get_deck(
    deck_id: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific deck"""
    deck_service = DeckService(db)
    user_id = current_user.id if current_user else None
    deck = await deck_service.get_deck(deck_id, user_id)
    return DeckResponse(
        id=deck.id,
        owner_id=deck.owner_id,
        title=deck.title,
        description=deck.description,
        deck_type=deck.deck_type,
        source_language=deck.source_language,
        target_language=deck.target_language,
        is_official=deck.is_official,
        is_public=deck.is_public,
        card_count=deck.card_count,
        created_at=deck.created_at,
        updated_at=deck.updated_at,
    )


@router.put("/{deck_id}", response_model=DeckResponse)
async def update_deck(
    deck_id: str,
    data: DeckUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a deck"""
    deck_service = DeckService(db)
    deck = await deck_service.update_deck(deck_id, current_user.id, data)
    return DeckResponse(
        id=deck.id,
        owner_id=deck.owner_id,
        title=deck.title,
        description=deck.description,
        deck_type=deck.deck_type,
        source_language=deck.source_language,
        target_language=deck.target_language,
        is_official=deck.is_official,
        is_public=deck.is_public,
        card_count=deck.card_count,
        created_at=deck.created_at,
        updated_at=deck.updated_at,
    )


@router.delete("/{deck_id}")
async def delete_deck(
    deck_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a deck and all its cards"""
    deck_service = DeckService(db)
    await deck_service.delete_deck(deck_id, current_user.id)
    return {"message": "Deck deleted successfully"}


@router.post("/{deck_id}/copy", response_model=DeckResponse)
async def copy_deck(
    deck_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Copy an official/public deck to your collection"""
    deck_service = DeckService(db)
    deck = await deck_service.copy_deck(
        deck_id, current_user.id, current_user.limits
    )
    return DeckResponse(
        id=deck.id,
        owner_id=deck.owner_id,
        title=deck.title,
        description=deck.description,
        deck_type=deck.deck_type,
        source_language=deck.source_language,
        target_language=deck.target_language,
        is_official=deck.is_official,
        is_public=deck.is_public,
        card_count=deck.card_count,
        created_at=deck.created_at,
        updated_at=deck.updated_at,
    )
