"""add items table

Revision ID: e8a91f7c3d21
Revises: ad69a967bc8a
Create Date: 2025-11-24 16:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = 'e8a91f7c3d21'
down_revision = 'ad69a967bc8a'
branch_labels = None
depends_on = None


def upgrade():
    conn = op.get_bind()
    inspector = inspect(conn)
    existing_tables = inspector.get_table_names()
    
    if 'items' not in existing_tables:
        op.create_table('items',
            sa.Column('id', sa.String(), nullable=False),
            sa.Column('user_id', sa.String(), nullable=True),
            sa.Column('name', sa.String(), nullable=False),
            sa.Column('system', sa.String(), nullable=True),
            sa.Column('item_type', sa.String(), nullable=False),
            sa.Column('rarity', sa.String(), nullable=False),
            sa.Column('theme_tags', sa.Text(), nullable=True),
            sa.Column('attunement', sa.Boolean(), nullable=True),
            sa.Column('item_level', sa.Integer(), nullable=True),
            sa.Column('bulk', sa.String(), nullable=True),
            sa.Column('pf2e_traits', sa.Text(), nullable=True),
            sa.Column('activation', sa.Text(), nullable=True),
            sa.Column('effects', sa.Text(), nullable=True),
            sa.Column('drawbacks', sa.Text(), nullable=True),
            sa.Column('flavor', sa.Text(), nullable=True),
            sa.Column('lore', sa.Text(), nullable=True),
            sa.Column('stats', sa.Text(), nullable=True),
            sa.Column('pdf_path', sa.String(), nullable=True),
            sa.Column('share_status', sa.String(), nullable=True),
            sa.Column('created_at', sa.DateTime(), nullable=True),
            sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index(op.f('ix_items_user_id'), 'items', ['user_id'], unique=False)


def downgrade():
    op.drop_index(op.f('ix_items_user_id'), table_name='items')
    op.drop_table('items')
