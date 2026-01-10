"""Language detection utilities for TTS"""
from typing import Optional
import logging
from langdetect import detect, LangDetectException

logger = logging.getLogger(__name__)

# Mapping of langdetect codes to common language codes
# langdetect returns ISO 639-1 codes which mostly match our needs
LANGUAGE_CODE_MAP = {
    "en": "en",
    "pl": "pl",
    "de": "de",
    "fr": "fr",
    "es": "es",
    "it": "it",
    "pt": "pt",
    "ru": "ru",
    "ja": "ja",
    "ko": "ko",
    "zh-cn": "zh",
    "zh-tw": "zh",
    "ar": "ar",
    "hi": "hi",
    "nl": "nl",
    "sv": "sv",
    "no": "no",
    "da": "da",
    "fi": "fi",
    "tr": "tr",
    "cs": "cs",
    "uk": "uk",
}


def detect_language(text: str, fallback: str = "en") -> str:
    """
    Detect the language of the given text.

    Args:
        text: Text to detect language from
        fallback: Fallback language code if detection fails (default: "en")

    Returns:
        Language code (e.g., "en", "pl", "de")
    """
    if not text or not text.strip():
        return fallback

    # Clean text for better detection
    clean_text = text.strip()

    # If text is very short, detection might be unreliable
    if len(clean_text) < 3:
        logger.debug(f"Text too short for reliable detection: {clean_text}")
        return fallback

    try:
        detected = detect(clean_text)
        # Map to our supported language codes
        language_code = LANGUAGE_CODE_MAP.get(detected, detected)
        logger.debug(f"Detected language '{language_code}' for text: {clean_text[:50]}")
        return language_code
    except LangDetectException as e:
        logger.warning(f"Language detection failed: {e}. Using fallback '{fallback}'")
        return fallback
    except Exception as e:
        logger.error(f"Unexpected error in language detection: {e}")
        return fallback


def get_tts_language(
    text: str,
    deck_language: Optional[str] = None,
    fallback: str = "en"
) -> str:
    """
    Get the appropriate language for TTS, preferring deck language,
    then auto-detection, then fallback.

    Args:
        text: Text to be spoken
        deck_language: Language from deck metadata (source_language or target_language)
        fallback: Fallback language if no other method works (default: "en")

    Returns:
        Language code suitable for TTS
    """
    # If deck has explicit language, use it
    if deck_language and deck_language.strip():
        logger.debug(f"Using deck language: {deck_language}")
        return deck_language.strip().lower()

    # Otherwise, detect from text
    return detect_language(text, fallback)
