from .auth import router as auth_router
from .decks import router as decks_router
from .cards import router as cards_router
from .learning import router as learning_router
from .tts import router as tts_router

__all__ = [
    "auth_router",
    "decks_router",
    "cards_router",
    "learning_router",
    "tts_router",
]

