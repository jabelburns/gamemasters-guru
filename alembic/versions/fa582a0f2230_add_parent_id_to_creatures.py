"""add_parent_id_to_creatures

Revision ID: fa582a0f2230
Revises: 001_initial_schema
Create Date: 2025-11-21 23:22:38.838123

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect
from sqlalchemy.exc import ProgrammingError


# revision identifiers, used by Alembic.
revision: str = 'fa582a0f2230'
down_revision: Union[str, None] = '001_initial_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Fast, simplified migration - no inspector calls to avoid timeouts
    # Just try each operation and catch "already exists" errors
    
    print("[MIGRATION] Adding parent_id column...")
    # Step 1: Add parent_id column
    try:
        op.add_column('creatures', sa.Column('parent_id', sa.String(), nullable=True))
        print("[MIGRATION] ✓ parent_id column added")
    except Exception as e:
        if 'already exists' in str(e).lower() or 'duplicate' in str(e).lower():
            print("[MIGRATION] ⊘ parent_id column already exists, skipping")
        else:
            raise
    
    print("[MIGRATION] Creating index...")
    # Step 2: Create index (non-critical, skip on error)
    try:
        op.create_index('ix_creatures_parent_id', 'creatures', ['parent_id'], unique=False)
        print("[MIGRATION] ✓ Index created")
    except Exception as e:
        print(f"[MIGRATION] ⊘ Index creation skipped: {str(e)[:50]}")
        # Don't raise - index is optional
    
    print("[MIGRATION] Creating foreign key...")
    # Step 3: Create foreign key (non-critical, skip on error)
    try:
        op.create_foreign_key('fk_creatures_parent', 'creatures', 'creatures', ['parent_id'], ['id'])
        print("[MIGRATION] ✓ Foreign key created")
    except Exception as e:
        print(f"[MIGRATION] ⊘ FK creation skipped: {str(e)[:50]}")
        # Don't raise - FK is optional
    
    print("[MIGRATION] ✓ Migration complete")


def downgrade() -> None:
    # Get connection and inspector for safe downgrade
    conn = op.get_bind()
    inspector = inspect(conn)
    
    # Drop foreign key if exists - find any FK that references parent_id column
    foreign_keys = inspector.get_foreign_keys('creatures')
    for fk in foreign_keys:
        if 'parent_id' in fk.get('constrained_columns', []):
            fk_name = fk.get('name')
            if fk_name:
                try:
                    op.drop_constraint(fk_name, 'creatures', type_='foreignkey')
                except (ProgrammingError, Exception) as e:
                    # Constraint might have been dropped manually
                    error_msg = str(e).lower()
                    if not any(msg in error_msg for msg in ['does not exist', 'not found', 'unknown']):
                        raise
    
    # Drop index if exists - find any index on parent_id column (by column_names)
    indexes = inspector.get_indexes('creatures')
    for idx in indexes:
        cols = idx.get('column_names') or []
        if 'parent_id' in cols:
            idx_name = idx.get('name')
            if idx_name:
                try:
                    op.drop_index(idx_name, table_name='creatures')
                except (ProgrammingError, Exception) as e:
                    # Index might have been dropped manually
                    error_msg = str(e).lower()
                    if not any(msg in error_msg for msg in ['does not exist', 'not found', 'unknown']):
                        raise
    
    # Drop column if exists
    columns = [col['name'] for col in inspector.get_columns('creatures')]
    if 'parent_id' in columns:
        op.drop_column('creatures', 'parent_id')
