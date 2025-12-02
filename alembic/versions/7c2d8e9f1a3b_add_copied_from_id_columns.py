"""Add copied_from_id columns to all content tables

Revision ID: 7c2d8e9f1a3b
Revises: 6b1756af5eab
Create Date: 2025-11-26

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


# revision identifiers, used by Alembic.
revision = '7c2d8e9f1a3b'
down_revision = '6b1756af5eab'
branch_labels = None
depends_on = None


def column_exists(table_name: str, column_name: str) -> bool:
    """Check if a column exists in a table."""
    bind = op.get_bind()
    inspector = inspect(bind)
    columns = [col['name'] for col in inspector.get_columns(table_name)]
    return column_name in columns


def upgrade():
    # Add copied_from_id to creatures table (self-reference for manual copies)
    if not column_exists('creatures', 'copied_from_id'):
        op.add_column('creatures', sa.Column('copied_from_id', sa.String(), nullable=True))
    else:
        print("[MIGRATION] Column 'creatures.copied_from_id' already exists, skipping")
    
    # Add copied_from_id to items table
    if not column_exists('items', 'copied_from_id'):
        op.add_column('items', sa.Column('copied_from_id', sa.String(), nullable=True))
    else:
        print("[MIGRATION] Column 'items.copied_from_id' already exists, skipping")
    
    # Add copied_from_id to dungeons table
    if not column_exists('dungeons', 'copied_from_id'):
        op.add_column('dungeons', sa.Column('copied_from_id', sa.String(), nullable=True))
    else:
        print("[MIGRATION] Column 'dungeons.copied_from_id' already exists, skipping")
    
    # Add copied_from_id to loot_bundles table
    if not column_exists('loot_bundles', 'copied_from_id'):
        op.add_column('loot_bundles', sa.Column('copied_from_id', sa.String(), nullable=True))
    else:
        print("[MIGRATION] Column 'loot_bundles.copied_from_id' already exists, skipping")
    
    # Add copied_from_id to quests table
    if not column_exists('quests', 'copied_from_id'):
        op.add_column('quests', sa.Column('copied_from_id', sa.String(), nullable=True))
    else:
        print("[MIGRATION] Column 'quests.copied_from_id' already exists, skipping")
    
    # Add copied_from_id to puzzles table
    if not column_exists('puzzles', 'copied_from_id'):
        op.add_column('puzzles', sa.Column('copied_from_id', sa.String(), nullable=True))
    else:
        print("[MIGRATION] Column 'puzzles.copied_from_id' already exists, skipping")


def downgrade():
    if column_exists('puzzles', 'copied_from_id'):
        op.drop_column('puzzles', 'copied_from_id')
    if column_exists('quests', 'copied_from_id'):
        op.drop_column('quests', 'copied_from_id')
    if column_exists('loot_bundles', 'copied_from_id'):
        op.drop_column('loot_bundles', 'copied_from_id')
    if column_exists('dungeons', 'copied_from_id'):
        op.drop_column('dungeons', 'copied_from_id')
    if column_exists('items', 'copied_from_id'):
        op.drop_column('items', 'copied_from_id')
    if column_exists('creatures', 'copied_from_id'):
        op.drop_column('creatures', 'copied_from_id')
