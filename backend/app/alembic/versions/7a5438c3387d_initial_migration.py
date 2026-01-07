"""Initial schema

Revision ID: 7a5438c3387d
Revises:
Create Date: 2025-12-30 10:39:49.473623

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "7a5438c3387d"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    user_role_enum = sa.Enum("user", "admin", name="userrole")
    plan_type_enum = sa.Enum("free", "premium", "pro", name="plantype")
    deck_type_enum = sa.Enum(
        "language", "definition", "qa", "concept", "quiz", "custom", name="decktype"
    )

    user_role_enum.create(op.get_bind(), checkfirst=True)
    plan_type_enum.create(op.get_bind(), checkfirst=True)
    deck_type_enum.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False, unique=True),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("role", user_role_enum, nullable=False, server_default="user"),
        sa.Column("plan_type", plan_type_enum, nullable=False, server_default="free"),
        sa.Column("language_preference", sa.String(length=10), nullable=False, server_default="en"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("features_enabled", sa.JSON(), nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column(
            "limits",
            sa.JSON(),
            nullable=False,
            server_default=sa.text(
                """'{"max_decks": 10, "max_cards_per_deck": 100, "tts_enabled": true, "advanced_stats": false}'::jsonb"""
            ),
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "decks",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("owner_id", sa.String(), sa.ForeignKey("users.id", ondelete="SET NULL"), index=True),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.String(length=1000)),
        sa.Column("deck_type", deck_type_enum, nullable=False, server_default="custom"),
        sa.Column("source_language", sa.String(length=10)),
        sa.Column("target_language", sa.String(length=10)),
        sa.Column("is_official", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("is_public", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("card_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index("ix_decks_owner_id", "decks", ["owner_id"])

    op.create_table(
        "flashcards",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("deck_id", sa.String(), sa.ForeignKey("decks.id", ondelete="CASCADE"), nullable=False),
        sa.Column("front_content", sa.String(length=5000), nullable=False),
        sa.Column("back_content", sa.String(length=5000), nullable=False),
        sa.Column("image_path", sa.String(length=500)),
        sa.Column("audio_path", sa.String(length=500)),
        sa.Column("metadata", sa.JSON(), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("position", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index("ix_flashcards_deck_id", "flashcards", ["deck_id"])

    op.create_table(
        "user_card_progress",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("user_id", sa.String(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("card_id", sa.String(), sa.ForeignKey("flashcards.id", ondelete="CASCADE"), nullable=False),
        sa.Column("deck_id", sa.String(), sa.ForeignKey("decks.id", ondelete="CASCADE"), nullable=False),
        sa.Column("repetition_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("ease_factor", sa.Float(), nullable=False, server_default="2.5"),
        sa.Column("interval", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("next_review_at", sa.Date(), nullable=False),
        sa.Column("last_review_at", sa.DateTime(timezone=True)),
        sa.Column("total_reviews", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("correct_reviews", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.UniqueConstraint("user_id", "card_id", name="uq_user_card_progress"),
    )
    op.create_index("ix_user_card_progress_user_id", "user_card_progress", ["user_id"])
    op.create_index("ix_user_card_progress_card_id", "user_card_progress", ["card_id"])
    op.create_index("ix_user_card_progress_deck_id", "user_card_progress", ["deck_id"])
    op.create_index("ix_user_card_progress_next_review_at", "user_card_progress", ["next_review_at"])

    op.create_table(
        "learning_sessions",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("user_id", sa.String(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("deck_id", sa.String(), sa.ForeignKey("decks.id", ondelete="CASCADE"), nullable=False),
        sa.Column("cards_reviewed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("cards_correct", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("duration_seconds", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index("ix_learning_sessions_user_id", "learning_sessions", ["user_id"])
    op.create_index("ix_learning_sessions_deck_id", "learning_sessions", ["deck_id"])


def downgrade() -> None:
    op.drop_index("ix_learning_sessions_deck_id", table_name="learning_sessions")
    op.drop_index("ix_learning_sessions_user_id", table_name="learning_sessions")
    op.drop_table("learning_sessions")

    op.drop_index("ix_user_card_progress_next_review_at", table_name="user_card_progress")
    op.drop_index("ix_user_card_progress_deck_id", table_name="user_card_progress")
    op.drop_index("ix_user_card_progress_card_id", table_name="user_card_progress")
    op.drop_index("ix_user_card_progress_user_id", table_name="user_card_progress")
    op.drop_table("user_card_progress")

    op.drop_index("ix_flashcards_deck_id", table_name="flashcards")
    op.drop_table("flashcards")

    op.drop_index("ix_decks_owner_id", table_name="decks")
    op.drop_table("decks")

    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")

    deck_type_enum = sa.Enum(
        "language", "definition", "qa", "concept", "quiz", "custom", name="decktype"
    )
    plan_type_enum = sa.Enum("free", "premium", "pro", name="plantype")
    user_role_enum = sa.Enum("user", "admin", name="userrole")

    deck_type_enum.drop(op.get_bind(), checkfirst=True)
    plan_type_enum.drop(op.get_bind(), checkfirst=True)
    user_role_enum.drop(op.get_bind(), checkfirst=True)
