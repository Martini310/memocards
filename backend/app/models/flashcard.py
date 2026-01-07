from sqlalchemy import String, Integer, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, Dict, Any, List, TYPE_CHECKING

from app.db.base import Base, TimestampMixin, generate_uuid

if TYPE_CHECKING:
    from app.models.deck import Deck
    from app.models.progress import UserCardProgress


class Flashcard(Base, TimestampMixin):
    """Flashcard model for individual learning cards"""

    __tablename__ = "flashcards"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=generate_uuid, index=True
    )

    deck_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("decks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Core content
    front_content: Mapped[str] = mapped_column(String(5000), nullable=False)
    back_content: Mapped[str] = mapped_column(String(5000), nullable=False)

    # Optional media
    image_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    audio_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Extensible metadata (JSONB in PostgreSQL)
    extra_data: Mapped[Dict[str, Any]] = mapped_column(
        "metadata",  # 👈 nazwa kolumny w DB
        JSON,
        default=dict,
        nullable=False,
    )

    # Ordering within deck
    position: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships (STRING REFERENCES!)
    deck: Mapped["Deck"] = relationship(
        "Deck",
        back_populates="flashcards",
    )

    user_progress: Mapped[List["UserCardProgress"]] = relationship(
        "UserCardProgress",
        back_populates="card",
        cascade="all, delete-orphan",
    )