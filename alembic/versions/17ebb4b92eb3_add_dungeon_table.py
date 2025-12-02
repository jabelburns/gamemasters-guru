"""add_dungeon_table

Revision ID: 17ebb4b92eb3
Revises: 4ad317ee85ae
Create Date: 2025-11-24 23:42:39.213778

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


# revision identifiers, used by Alembic.
revision: str = '17ebb4b92eb3'
down_revision: Union[str, None] = '4ad317ee85ae'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Check if table already exists before creating (idempotent migration)
    conn = op.get_bind()
    inspector = inspect(conn)
    existing_tables = inspector.get_table_names()
    
    if 'dungeons' not in existing_tables:
        op.create_table('dungeons',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('system', sa.String(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('party_level', sa.Integer(), nullable=True),
        sa.Column('party_size', sa.Integer(), nullable=True),
        sa.Column('size', sa.String(), nullable=True),
        sa.Column('theme', sa.String(), nullable=True),
        sa.Column('boss_creature_id', sa.String(), nullable=True),
        sa.Column('rooms', sa.Text(), nullable=True),
        sa.Column('hooks', sa.Text(), nullable=True),
        sa.Column('difficulty_notes', sa.Text(), nullable=True),
        sa.Column('map_path', sa.String(), nullable=True),
        sa.Column('map_prompt', sa.Text(), nullable=True),
        sa.Column('pdf_path', sa.String(), nullable=True),
        sa.Column('share_status', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['boss_creature_id'], ['creatures.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
        )
        
        # Check if index exists before creating
        existing_indexes = [idx['name'] for idx in inspector.get_indexes('dungeons')]
        if 'ix_dungeons_user_id' not in existing_indexes:
            op.create_index(op.f('ix_dungeons_user_id'), 'dungeons', ['user_id'], unique=False)
    else:
        print("[MIGRATION] Table 'dungeons' already exists, skipping creation")


def downgrade() -> None:
    conn = op.get_bind()
    inspector = inspect(conn)
    existing_tables = inspector.get_table_names()
    
    if 'dungeons' in existing_tables:
        op.drop_index(op.f('ix_dungeons_user_id'), table_name='dungeons')
        op.drop_table('dungeons')
