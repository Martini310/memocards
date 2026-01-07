from sqlalchemy import String, Integer, Float, ForeignKey, Date, DateTime, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional
from datetime import date, datetime

from ..db.base import Base, TimestampMixin, generate_uuid
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.flashcard import Flashcard
    from app.models.deck import Deck

class UserCardProgress(Base, TimestampMixin):
    """SM-2 spaced repetition progress per user per card"""
    
    __tablename__ = "user_card_progress"
    
    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=generate_uuid, index=True
    )
    user_id: Mapped[str] = mapped_column(
        String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    card_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("flashcards.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    deck_id: Mapped[str] = mapped_column(
        String, ForeignKey("decks.id", ondelete="CASCADE"), nullable=False, index=True
    )
    
    # SM-2 Algorithm fields
    repetition_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    ease_factor: Mapped[float] = mapped_column(Float, default=2.5, nullable=False)
    interval: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Scheduling
    next_review_at: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    last_review_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    
    # Stats
    total_reviews: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    correct_reviews: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="card_progress")
    card: Mapped["Flashcard"] = relationship("Flashcard", back_populates="user_progress")
    deck: Mapped["Deck"] = relationship("Deck", back_populates="user_progress")
    
    # Unique constraint: one progress record per user-card pair
    __table_args__ = (
        UniqueConstraint("user_id", "card_id", name="uq_user_card_progress"),
    )


class LearningSession(Base, TimestampMixin):
    """Track learning sessions for statistics"""
    
    __tablename__ = "learning_sessions"
    
    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=generate_uuid, index=True
    )
    user_id: Mapped[str] = mapped_column(
        String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    deck_id: Mapped[str] = mapped_column(
        String, ForeignKey("decks.id", ondelete="CASCADE"), nullable=False, index=True
    )
    
    cards_reviewed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    cards_correct: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    duration_seconds: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="learning_sessions")
    deck: Mapped["Deck"] = relationship("Deck")
