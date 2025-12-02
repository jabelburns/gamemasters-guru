"""add_loot_quest_puzzle_tables

Revision ID: 1aa11c404dde
Revises: 17ebb4b92eb3
Create Date: 2025-11-25 01:52:12.610927

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


# revision identifiers, used by Alembic.
revision: str = '1aa11c404dde'
down_revision: Union[str, None] = '17ebb4b92eb3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    inspector = inspect(conn)
    existing_tables = inspector.get_table_names()
    
    if 'loot_bundles' not in existing_tables:
        op.create_table('loot_bundles',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('system', sa.String(), nullable=True),
        sa.Column('tier', sa.String(), nullable=True),
        sa.Column('party_level', sa.Integer(), nullable=True),
        sa.Column('loot_type', sa.String(), nullable=True),
        sa.Column('theme', sa.String(), nullable=True),
        sa.Column('associated_creature_id', sa.String(), nullable=True),
        sa.Column('associated_dungeon_id', sa.String(), nullable=True),
        sa.Column('contents', sa.Text(), nullable=True),
        sa.Column('lore', sa.Text(), nullable=True),
        sa.Column('tags', sa.Text(), nullable=True),
        sa.Column('pdf_path', sa.String(), nullable=True),
        sa.Column('share_status', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['associated_creature_id'], ['creatures.id'], ),
        sa.ForeignKeyConstraint(['associated_dungeon_id'], ['dungeons.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
        )
        op.create_index(op.f('ix_loot_bundles_user_id'), 'loot_bundles', ['user_id'], unique=False)
    else:
        print("[MIGRATION] Table 'loot_bundles' already exists, skipping creation")
    
    if 'quests' not in existing_tables:
        op.create_table('quests',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=True),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('system', sa.String(), nullable=True),
        sa.Column('scope', sa.String(), nullable=True),
        sa.Column('tone', sa.String(), nullable=True),
        sa.Column('associated_creature_id', sa.String(), nullable=True),
        sa.Column('associated_dungeon_id', sa.String(), nullable=True),
        sa.Column('associated_loot_id', sa.String(), nullable=True),
        sa.Column('hook', sa.Text(), nullable=True),
        sa.Column('objective', sa.Text(), nullable=True),
        sa.Column('steps', sa.Text(), nullable=True),
        sa.Column('rewards', sa.Text(), nullable=True),
        sa.Column('tags', sa.Text(), nullable=True),
        sa.Column('pdf_path', sa.String(), nullable=True),
        sa.Column('share_status', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['associated_creature_id'], ['creatures.id'], ),
        sa.ForeignKeyConstraint(['associated_dungeon_id'], ['dungeons.id'], ),
        sa.ForeignKeyConstraint(['associated_loot_id'], ['loot_bundles.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
        )
        op.create_index(op.f('ix_quests_user_id'), 'quests', ['user_id'], unique=False)
    else:
        print("[MIGRATION] Table 'quests' already exists, skipping creation")
    
    if 'puzzles' not in existing_tables:
        op.create_table('puzzles',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=True),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('puzzle_type', sa.String(), nullable=True),
        sa.Column('difficulty', sa.String(), nullable=True),
        sa.Column('theme', sa.String(), nullable=True),
        sa.Column('associated_creature_id', sa.String(), nullable=True),
        sa.Column('associated_dungeon_id', sa.String(), nullable=True),
        sa.Column('associated_quest_id', sa.String(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('challenge_text', sa.Text(), nullable=True),
        sa.Column('solution', sa.Text(), nullable=True),
        sa.Column('hints', sa.Text(), nullable=True),
        sa.Column('failure_consequences', sa.Text(), nullable=True),
        sa.Column('success_outcome', sa.Text(), nullable=True),
        sa.Column('tags', sa.Text(), nullable=True),
        sa.Column('pdf_path', sa.String(), nullable=True),
        sa.Column('share_status', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['associated_creature_id'], ['creatures.id'], ),
        sa.ForeignKeyConstraint(['associated_dungeon_id'], ['dungeons.id'], ),
        sa.ForeignKeyConstraint(['associated_quest_id'], ['quests.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
        )
        op.create_index(op.f('ix_puzzles_user_id'), 'puzzles', ['user_id'], unique=False)
    else:
        print("[MIGRATION] Table 'puzzles' already exists, skipping creation")


def downgrade() -> None:
    conn = op.get_bind()
    inspector = inspect(conn)
    existing_tables = inspector.get_table_names()
    
    if 'puzzles' in existing_tables:
        op.drop_index(op.f('ix_puzzles_user_id'), table_name='puzzles')
        op.drop_table('puzzles')
    
    if 'quests' in existing_tables:
        op.drop_index(op.f('ix_quests_user_id'), table_name='quests')
        op.drop_table('quests')
    
    if 'loot_bundles' in existing_tables:
        op.drop_index(op.f('ix_loot_bundles_user_id'), table_name='loot_bundles')
        op.drop_table('loot_bundles')
