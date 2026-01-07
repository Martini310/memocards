import hashlib
import aiofiles
from pathlib import Path
from typing import Optional
from fastapi import HTTPException, status
import httpx
import logging

from ..core.config import settings

logger = logging.getLogger(__name__)


class TTSService:
    """Text-to-Speech service with OpenAI TTS primary and browser fallback"""
    
    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY
        self.audio_dir = settings.UPLOAD_DIR / "audio"
        self.audio_dir.mkdir(parents=True, exist_ok=True)
        
        # OpenAI TTS configuration
        self.tts_url = "https://api.openai.com/v1/audio/speech"
        self.model = "tts-1"
        self.default_voice = "alloy"
        
        # Voice mapping for different languages
        self.voice_map = {
            "en": "alloy",
            "pl": "nova",
            "de": "echo",
            "fr": "shimmer",
            "es": "fable",
            "it": "onyx",
        }
    
    def _get_cache_path(self, text: str, language: str) -> Path:
        """Generate a unique cache path for the text"""
        text_hash = hashlib.md5(f"{text}:{language}".encode()).hexdigest()
        return self.audio_dir / f"{text_hash}.mp3"
    
    async def generate_speech(
        self, text: str, language: str = "en"
    ) -> Optional[str]:
        """
        Generate TTS audio for text.
        Returns relative path to audio file, or None if TTS unavailable.
        """
        if not text or not text.strip():
            return None
        
        # Check cache first
        cache_path = self._get_cache_path(text, language)
        if cache_path.exists():
            return f"audio/{cache_path.name}"
        
        # Try OpenAI TTS
        if self.api_key:
            try:
                return await self._generate_openai_tts(text, language, cache_path)
            except Exception as e:
                logger.warning(f"OpenAI TTS failed: {e}")
        
        # Return None - frontend will use browser TTS as fallback
        return None
    
    async def _generate_openai_tts(
        self, text: str, language: str, cache_path: Path
    ) -> str:
        """Generate audio using OpenAI TTS API"""
        voice = self.voice_map.get(language, self.default_voice)
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.tts_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.model,
                    "input": text[:4096],  # OpenAI limit
                    "voice": voice,
                    "response_format": "mp3",
                },
                timeout=30.0,
            )
            
            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail=f"TTS generation failed: {response.text}",
                )
            
            # Save audio file
            async with aiofiles.open(cache_path, "wb") as f:
                await f.write(response.content)
            
            return f"audio/{cache_path.name}"
    
    def get_audio_path(self, relative_path: str) -> Optional[Path]:
        """Get full path for an audio file"""
        if not relative_path:
            return None
        full_path = settings.UPLOAD_DIR / relative_path
        return full_path if full_path.exists() else None
    
    async def delete_audio(self, relative_path: str) -> bool:
        """Delete an audio file"""
        if not relative_path:
            return False
        full_path = settings.UPLOAD_DIR / relative_path
        if full_path.exists():
            full_path.unlink()
            return True
        return False

