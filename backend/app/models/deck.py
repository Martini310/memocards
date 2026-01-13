from sqlalchemy import String, Boolean, Integer, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List
import enum

from ..db.base import Base, TimestampMixin, generate_uuid

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.flashcard import Flashcard
    from app.models.progress import UserCardProgress


class DeckType(str, enum.Enum):
    """Types of learning decks"""
    LANGUAGE = "language"
    DEFINITION = "definition"
    QA = "qa"  # Question-Answer
    CONCEPT = "concept"
    QUIZ = "quiz"
    CUSTOM = "custom"


class Deck(Base, TimestampMixin):
    """Deck model for organizing flashcards"""
    
    __tablename__ = "decks"
    
    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=generate_uuid, index=True
    )
    owner_id: Mapped[Optional[str]] = mapped_column(
        String, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    deck_type: Mapped[DeckType] = mapped_column(
        SQLEnum(DeckType), default=DeckType.CUSTOM, nullable=False
    )
    
    # Language-specific (optional)
    source_language: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    target_language: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    
    # Flags
    is_official: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_public: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Track original deck if this is a copy
    source_deck_id: Mapped[Optional[str]] = mapped_column(
        String, ForeignKey("decks.id", ondelete="SET NULL"), nullable=True, index=True
    )
    
    # Stats (denormalized for performance)
    card_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Relationships
    owner: Mapped[Optional["User"]] = relationship("User", back_populates="decks")
    flashcards: Mapped[List["Flashcard"]] = relationship(
        "Flashcard", back_populates="deck", cascade="all, delete-orphan"
    )
    user_progress: Mapped[List["UserCardProgress"]] = relationship(
        "UserCardProgress", back_populates="deck"
    )

