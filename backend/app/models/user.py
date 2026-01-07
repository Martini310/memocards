from sqlalchemy import String, Boolean, JSON, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, Dict, Any
import enum

from ..db.base import Base, TimestampMixin, generate_uuid


class UserRole(str, enum.Enum):
    USER = "user"
    ADMIN = "admin"


class PlanType(str, enum.Enum):
    FREE = "free"
    PREMIUM = "premium"
    PRO = "pro"


class User(Base, TimestampMixin):
    """User model for authentication and user management"""
    
    __tablename__ = "users"
    
    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=generate_uuid, index=True
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        SQLEnum(UserRole), default=UserRole.USER, nullable=False
    )
    plan_type: Mapped[PlanType] = mapped_column(
        SQLEnum(PlanType), default=PlanType.FREE, nullable=False
    )
    language_preference: Mapped[str] = mapped_column(
        String(10), default="en", nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    # Monetization-ready fields (stored as JSONB in PostgreSQL)
    features_enabled: Mapped[List[str]] = mapped_column(
        JSON, default=list, nullable=False
    )
    limits: Mapped[Dict[str, Any]] = mapped_column(
        JSON,
        default=lambda: {
            "max_decks": 10,
            "max_cards_per_deck": 100,
            "tts_enabled": True,
            "advanced_stats": False,
        },
        nullable=False,
    )
    
    # Relationships
    decks: Mapped[List["Deck"]] = relationship(
        "Deck", back_populates="owner", cascade="all, delete-orphan"
    )
    card_progress: Mapped[List["UserCardProgress"]] = relationship(
        "UserCardProgress", back_populates="user", cascade="all, delete-orphan"
    )
    learning_sessions: Mapped[List["LearningSession"]] = relationship(
        "LearningSession", back_populates="user", cascade="all, delete-orphan"
    )

    # Refresh tokens for token rotation/revocation
    refresh_tokens: Mapped[List["RefreshToken"]] = relationship(
        "RefreshToken", back_populates="user", cascade="all, delete-orphan"
    )

