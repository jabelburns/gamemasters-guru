"""Add mutation_data field and server defaults for mutation tracking (Idempotent)

Revision ID: ad69a967bc8a
Revises: a13923502de4
Create Date: 2025-11-23 21:32:19.951079

This migration is idempotent - it checks if columns exist before adding them.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


# revision identifiers, used by Alembic.
revision: str = 'ad69a967bc8a'
down_revision: Union[str, None] = 'a13923502de4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Get connection and inspector to check existing columns
    conn = op.get_bind()
    inspector = inspect(conn)
    
    # Helper function to check if column exists
    def column_exists(table_name: str, column_name: str) -> bool:
        columns = inspector.get_columns(table_name)
        return any(col['name'] == column_name for col in columns)
    
    # Add mutation_data column if it doesn't exist
    if not column_exists('creatures', 'mutation_data'):
        op.add_column('creatures', sa.Column('mutation_data', sa.Text(), server_default='{}', nullable=True))
    else:
        # Column exists, but ensure it has the server_default
        # Note: This is a no-op if the default is already set
        op.alter_column('creatures', 'mutation_data', server_default='{}')


def downgrade() -> None:
    # Get connection and inspector to check existing columns
    conn = op.get_bind()
    inspector = inspect(conn)
    
    # Helper function to check if column exists
    def column_exists(table_name: str, column_name: str) -> bool:
        columns = inspector.get_columns(table_name)
        return any(col['name'] == column_name for col in columns)
    
    # Drop column only if it exists
    if column_exists('creatures', 'mutation_data'):
        op.drop_column('creatures', 'mutation_data')
