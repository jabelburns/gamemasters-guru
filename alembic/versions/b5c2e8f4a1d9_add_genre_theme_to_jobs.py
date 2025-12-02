"""add genre_theme to jobs

Revision ID: b5c2e8f4a1d9
Revises: 7c2d8e9f1a3b
Create Date: 2025-01-01 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b5c2e8f4a1d9'
down_revision = '7c2d8e9f1a3b'
branch_labels = None
depends_on = None


def upgrade():
    # Add genre_theme column to jobs table with default value
    op.add_column('jobs', sa.Column('genre_theme', sa.String(), nullable=True, server_default='fantasy'))
    
    # Update existing rows to have the default value
    op.execute("UPDATE jobs SET genre_theme = 'fantasy' WHERE genre_theme IS NULL")


def downgrade():
    op.drop_column('jobs', 'genre_theme')
