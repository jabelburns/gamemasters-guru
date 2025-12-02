"""Add mutation chain tracking fields (Idempotent)

Revision ID: a13923502de4
Revises: fa582a0f2230
Create Date: 2025-11-23 21:29:15.096398

This migration is idempotent - it checks if columns exist before adding them.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


# revision identifiers, used by Alembic.
revision: str = 'a13923502de4'
down_revision: Union[str, None] = 'fa582a0f2230'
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
    
    # Add original_portrait_path column if it doesn't exist
    if not column_exists('creatures', 'original_portrait_path'):
        op.add_column('creatures', sa.Column('original_portrait_path', sa.String(), nullable=True))
    
    # Add mutation_order column if it doesn't exist
    if not column_exists('creatures', 'mutation_order'):
        op.add_column('creatures', sa.Column('mutation_order', sa.Text(), nullable=True))


def downgrade() -> None:
    # Get connection and inspector to check existing columns
    conn = op.get_bind()
    inspector = inspect(conn)
    
    # Helper function to check if column exists
    def column_exists(table_name: str, column_name: str) -> bool:
        columns = inspector.get_columns(table_name)
        return any(col['name'] == column_name for col in columns)
    
    # Drop columns only if they exist
    if column_exists('creatures', 'mutation_order'):
        op.drop_column('creatures', 'mutation_order')
    if column_exists('creatures', 'original_portrait_path'):
        op.drop_column('creatures', 'original_portrait_path')
