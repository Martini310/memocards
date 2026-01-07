from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ....services.tts_service import TTSService
from ....services.flashcard_service import FlashcardService
from ....core.dependencies import get_current_user
from ....models.user import User
from ....db.session import get_db

router = APIRouter(prefix="/tts", tags=["Text-to-Speech"])


class TTSRequest(BaseModel):
    text: str
    language: str = "en"


class TTSCardRequest(BaseModel):
    card_id: str
    side: str = "front"  # 'front' or 'back'
    language: str = "en"


@router.post("/generate")
async def generate_tts(
    data: TTSRequest,
    current_user: User = Depends(get_current_user),
):
    """Generate TTS audio for text"""
    # Check if TTS is enabled for user
    if not current_user.limits.get("tts_enabled", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="TTS is not enabled for your plan",
        )
    
    tts_service = TTSService()
    audio_path = await tts_service.generate_speech(data.text, data.language)
    
    if not audio_path:
        # Return null to signal frontend to use browser TTS
        return {"audio_path": None, "use_browser_tts": True}
    
    return {"audio_path": audio_path, "use_browser_tts": False}


@router.post("/card")
async def generate_card_tts(
    data: TTSCardRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate TTS for a flashcard and store the audio path"""
    if not current_user.limits.get("tts_enabled", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="TTS is not enabled for your plan",
        )
    
    card_service = FlashcardService(db)
    card = await card_service.get_card(data.card_id)
    
    text = card.front_content if data.side == "front" else card.back_content
    tts_service = TTSService()
    audio_path = await tts_service.generate_speech(text, data.language)
    
    if audio_path:
        # Update card with audio path
        await card_service.update_media(
            data.card_id, current_user.id, audio_path=audio_path
        )
    
    return {"audio_path": audio_path, "use_browser_tts": audio_path is None}
