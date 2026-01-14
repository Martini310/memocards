from fastapi import APIRouter, Depends, Query, UploadFile, File, Form
from fastapi.responses import Response
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
import urllib.parse

from ....schemas.deck import DeckCreate, DeckUpdate, DeckResponse, DeckListResponse
from ....services.deck_service import DeckService
from ....services.csv_service import parse_csv_file, generate_csv_export
from ....core.dependencies import get_current_user, get_optional_user
from ....models.user import User, UserRole
from ....models.flashcard import Flashcard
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


@router.post("/import", response_model=DeckResponse, status_code=201)
async def import_deck_from_csv(
    file: UploadFile = File(...),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    is_public: bool = Form(False),
    is_official: bool = Form(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Import a deck from CSV file.
    Standard users can choose private/public.
    Admins can also mark decks as official.
    """
    # Validate file type
    if not file.filename or not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be a CSV file"
        )
    
    # Read file content
    file_content = await file.read()
    
    # Parse and validate CSV
    csv_rows = parse_csv_file(file_content)
    
    # Validate official flag (only admins can set it)
    if is_official and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can create official decks"
        )
    
    # Create deck
    deck_service = DeckService(db)
    deck_create = DeckCreate(
        title=title,
        description=description,
        is_public=is_public,
    )
    
    if is_official and current_user.role == UserRole.ADMIN:
        deck = await deck_service.create_official_deck(deck_create)
    else:
        deck = await deck_service.create_deck(
            current_user.id, deck_create, current_user.limits
        )
    
    # Create flashcards from CSV data
    from ....repositories.flashcard_repository import FlashcardRepository
    card_repo = FlashcardRepository(db)
    
    flashcards = []
    for i, row in enumerate(csv_rows):
        card = Flashcard(
            deck_id=deck.id,
            front_content=row['front'],
            back_content=row['back'],
            position=i,
        )
        
        # Set optional image and audio paths
        if row.get('image_url'):
            card.image_path = row['image_url']
        if row.get('audio_url'):
            card.audio_path = row['audio_url']
        
        # Set metadata (context, hint, example, notes, tags, and any custom fields)
        metadata = row.get('metadata', {})
        if metadata:
            card.extra_data = metadata
        
        flashcards.append(card)
    
    if flashcards:
        await card_repo.create_many(flashcards)
        from ....repositories.deck_repository import DeckRepository
        deck_repo = DeckRepository(db)
        await deck_repo.increment_card_count(deck.id, len(flashcards))
        deck.card_count = len(flashcards)
    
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


@router.get("/{deck_id}/export")
async def export_deck_to_csv(
    deck_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Export a deck to CSV file.
    Users can only export their own decks or public/official decks.
    """
    deck_service = DeckService(db)
    deck = await deck_service.get_deck(deck_id, current_user.id)
    
    # Get all cards in the deck
    from ....repositories.flashcard_repository import FlashcardRepository
    card_repo = FlashcardRepository(db)
    cards = await card_repo.get_by_deck(deck_id)
    
    # Convert to dict format for CSV generation
    card_dicts = []
    for card in cards:
        card_dict = {
            'front_content': card.front_content,
            'back_content': card.back_content,
        }
        if card.image_path:
            card_dict['image_path'] = card.image_path
        if card.audio_path:
            card_dict['audio_path'] = card.audio_path
        if card.extra_data:
            card_dict['extra_data'] = card.extra_data
        card_dicts.append(card_dict)
    
    # Generate CSV
    csv_content = generate_csv_export(card_dicts)
    
    # Return as downloadable file
    # Handle Unicode characters in filename properly using RFC 5987 encoding
    # Create a safe ASCII filename for basic compatibility
    safe_ascii = deck.title.replace(' ', '_').replace('/', '_').replace('\\', '_')
    safe_ascii = ''.join(c if ord(c) < 128 and (c.isalnum() or c in '._-') else '_' for c in safe_ascii)
    safe_filename = f"{safe_ascii}.csv"
    
    # Use original filename with Unicode for UTF-8 encoded version
    original_filename = f"{deck.title.replace(' ', '_').replace('/', '_').replace('\\', '_')}.csv"
    encoded_filename = urllib.parse.quote(original_filename, safe='')
    
    # RFC 5987 format: provides both ASCII-safe and UTF-8 encoded filenames
    content_disposition = f'attachment; filename="{safe_filename}"; filename*=UTF-8\'\'{encoded_filename}'
    
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={
            "Content-Disposition": content_disposition
        }
    )
