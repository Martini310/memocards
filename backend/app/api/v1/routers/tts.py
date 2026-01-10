from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from ....services.tts_service import TTSService
from ....services.flashcard_service import FlashcardService
from ....repositories.deck_repository import DeckRepository
from ....core.dependencies import get_current_user
from ....core.language_utils import get_tts_language
from ....models.user import User
from ....db.session import get_db

router = APIRouter(prefix="/tts", tags=["Text-to-Speech"])


class TTSRequest(BaseModel):
    text: str
    language: Optional[str] = None  # Auto-detect if not provided
    deck_language: Optional[str] = None  # Deck's language hint


class TTSCardRequest(BaseModel):
    card_id: str
    side: str = "front"  # 'front' or 'back'
    language: Optional[str] = None  # Auto-detect if not provided


@router.post("/generate")
async def generate_tts(
    data: TTSRequest,
    current_user: User = Depends(get_current_user),
):
    """Generate TTS audio for text with automatic language detection"""
    # Check if TTS is enabled for user
    if not current_user.limits.get("tts_enabled", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="TTS is not enabled for your plan",
        )

    # Detect language if not provided
    language = get_tts_language(
        text=data.text,
        deck_language=data.language or data.deck_language,
        fallback="en"
    )

    tts_service = TTSService()
    audio_path = await tts_service.generate_speech(data.text, language)

    if not audio_path:
        # Return null to signal frontend to use browser TTS
        return {"audio_path": None, "use_browser_tts": True, "detected_language": language}

    return {"audio_path": audio_path, "use_browser_tts": False, "detected_language": language}


@router.post("/card")
async def generate_card_tts(
    data: TTSCardRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate TTS for a flashcard with automatic language detection based on deck and content"""
    if not current_user.limits.get("tts_enabled", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="TTS is not enabled for your plan",
        )

    card_service = FlashcardService(db)
    card = await card_service.get_card(data.card_id)

    # Get deck to check for language hints
    deck_repo = DeckRepository(db)
    deck = await deck_repo.get_by_id(card.deck_id)

    # Determine text and language based on side
    text = card.front if data.side == "front" else card.back

    # Use appropriate deck language: source for front, target for back
    deck_language = None
    if deck:
        deck_language = deck.source_language if data.side == "front" else deck.target_language

    # Detect language if not explicitly provided
    language = get_tts_language(
        text=text,
        deck_language=data.language or deck_language,
        fallback="en"
    )

    tts_service = TTSService()
    audio_path = await tts_service.generate_speech(text, language)

    if audio_path:
        # Update card with audio path
        await card_service.update_media(
            data.card_id, current_user.id, audio_path=audio_path
        )

    return {
        "audio_path": audio_path,
        "use_browser_tts": audio_path is None,
        "detected_language": language
    }
