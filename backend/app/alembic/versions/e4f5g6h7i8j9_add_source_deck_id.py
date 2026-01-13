"""add source_deck_id to decks

Revision ID: e4f5g6h7i8j9
Revises: d3b8c1f4e9b7
Create Date: 2025-12-30 18:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e4f5g6h7i8j9'
down_revision: Union[str, None] = 'd3b8c1f4e9b7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add source_deck_id column to decks table
    op.add_column('decks', sa.Column('source_deck_id', sa.String(), nullable=True))
    op.create_foreign_key(
        'fk_decks_source_deck_id',
        'decks', 'decks',
        ['source_deck_id'], ['id'],
        ondelete='SET NULL'
    )
    op.create_index('ix_decks_source_deck_id', 'decks', ['source_deck_id'], unique=False)


def downgrade() -> None:
    # Remove source_deck_id column from decks table
    op.drop_index('ix_decks_source_deck_id', table_name='decks')
    op.drop_constraint('fk_decks_source_deck_id', 'decks', type_='foreignkey')
    op.drop_column('decks', 'source_deck_id')
