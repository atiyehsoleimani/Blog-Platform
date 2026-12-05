"""add ai_allowed to posts

Revision ID: 8e3b6f0a2c71
Revises: 5a1c2e7d9b40
Create Date: 2026-12-05 14:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8e3b6f0a2c71'
down_revision: Union[str, Sequence[str], None] = '5a1c2e7d9b40'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # server_default gives every EXISTING post the value false (no permission yet)
    op.add_column('posts', sa.Column('ai_allowed', sa.Boolean(), server_default=sa.false(), nullable=False))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('posts', 'ai_allowed')
