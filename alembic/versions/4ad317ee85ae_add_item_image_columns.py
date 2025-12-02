"""Add image columns to items table

Revision ID: 4ad317ee85ae
Revises: e8a91f7c3d21
Create Date: 2025-11-24

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '4ad317ee85ae'
down_revision: Union[str, None] = 'e8a91f7c3d21'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    inspector = sa.inspect(conn)
    columns = [c['name'] for c in inspector.get_columns('items')]
    
    if 'image_path' not in columns:
        op.add_column('items', sa.Column('image_path', sa.String(), nullable=True))
    if 'image_prompt' not in columns:
        op.add_column('items', sa.Column('image_prompt', sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column('items', 'image_prompt')
    op.drop_column('items', 'image_path')
