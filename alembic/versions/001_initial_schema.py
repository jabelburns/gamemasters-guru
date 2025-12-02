"""Initial schema with all tables (Idempotent)

Revision ID: 001_initial_schema
Revises: 
Create Date: 2025-11-21 16:15:00.000000

This migration is idempotent - it checks if tables/indexes exist before creating them.
This allows it to run safely on databases that already have the schema (e.g., production).
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from sqlalchemy import inspect

# revision identifiers, used by Alembic.
revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Get connection and inspector to check existing tables/indexes
    conn = op.get_bind()
    inspector = inspect(conn)
    existing_tables = inspector.get_table_names()
    
    # Helper function to check if index exists
    def index_exists(table_name: str, index_name: str) -> bool:
        if table_name not in existing_tables:
            return False
        indexes = inspector.get_indexes(table_name)
        return any(idx['name'] == index_name for idx in indexes)
    
    # Create users table
    if 'users' not in existing_tables:
        op.create_table('users',
            sa.Column('id', sa.String(), nullable=False),
            sa.Column('created_at', sa.DateTime(), nullable=True),
            sa.Column('anon', sa.Boolean(), nullable=True),
            sa.PrimaryKeyConstraint('id')
        )
    
    # Create user_states table
    if 'user_states' not in existing_tables:
        op.create_table('user_states',
            sa.Column('user_id', sa.String(), nullable=False),
            sa.Column('is_premium', sa.Boolean(), nullable=True),
            sa.Column('last_generation_date', sa.Date(), nullable=True),
            sa.Column('generations_today', sa.Integer(), nullable=True),
            sa.Column('generation_version', sa.Integer(), nullable=True),
            sa.Column('updated_at', sa.DateTime(), nullable=True),
            sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
            sa.PrimaryKeyConstraint('user_id')
        )
    
    # Create uploads table
    if 'uploads' not in existing_tables:
        op.create_table('uploads',
            sa.Column('id', sa.String(), nullable=False),
            sa.Column('user_id', sa.String(), nullable=True),
            sa.Column('filename', sa.String(), nullable=False),
            sa.Column('content_type', sa.String(), nullable=True),
            sa.Column('path', sa.String(), nullable=False),
            sa.Column('created_at', sa.DateTime(), nullable=True),
            sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
            sa.PrimaryKeyConstraint('id')
        )
    
    if not index_exists('uploads', 'ix_uploads_user_id'):
        op.create_index(op.f('ix_uploads_user_id'), 'uploads', ['user_id'], unique=False)
    
    # Create creatures table
    if 'creatures' not in existing_tables:
        op.create_table('creatures',
            sa.Column('id', sa.String(), nullable=False),
            sa.Column('user_id', sa.String(), nullable=True),
            sa.Column('source_upload_id', sa.String(), nullable=True),
            sa.Column('name', sa.String(), nullable=True),
            sa.Column('kind', sa.String(), nullable=True),
            sa.Column('mode', sa.String(), nullable=True),
            sa.Column('alignment', sa.Float(), nullable=True),
            sa.Column('system', sa.String(), nullable=True),
            sa.Column('role', sa.String(), nullable=True),
            sa.Column('cr_value', sa.Float(), nullable=True),
            sa.Column('cr', sa.Float(), nullable=True),
            sa.Column('ac', sa.Integer(), nullable=True),
            sa.Column('hp', sa.Integer(), nullable=True),
            sa.Column('hp_dice', sa.String(), nullable=True),
            sa.Column('speed', sa.String(), nullable=True),
            sa.Column('str', sa.Integer(), nullable=True),
            sa.Column('dex', sa.Integer(), nullable=True),
            sa.Column('con', sa.Integer(), nullable=True),
            sa.Column('int', sa.Integer(), nullable=True),
            sa.Column('wis', sa.Integer(), nullable=True),
            sa.Column('cha', sa.Integer(), nullable=True),
            sa.Column('str_mod', sa.Integer(), nullable=True),
            sa.Column('dex_mod', sa.Integer(), nullable=True),
            sa.Column('con_mod', sa.Integer(), nullable=True),
            sa.Column('int_mod', sa.Integer(), nullable=True),
            sa.Column('wis_mod', sa.Integer(), nullable=True),
            sa.Column('cha_mod', sa.Integer(), nullable=True),
            sa.Column('skills', sa.Text(), nullable=True),
            sa.Column('senses', sa.Text(), nullable=True),
            sa.Column('resistances', sa.Text(), nullable=True),
            sa.Column('features', sa.Text(), nullable=True),
            sa.Column('actions', sa.Text(), nullable=True),
            sa.Column('attacks', sa.Text(), nullable=True),
            sa.Column('spells', sa.Text(), nullable=True),
            sa.Column('bonus_actions', sa.Text(), nullable=True),
            sa.Column('legendary_actions', sa.Text(), nullable=True),
            sa.Column('legendary_resistance', sa.Text(), nullable=True),
            sa.Column('abilities', sa.Text(), nullable=True),
            sa.Column('traits', sa.Text(), nullable=True),
            sa.Column('lore', sa.Text(), nullable=True),
            sa.Column('image_prompt', sa.Text(), nullable=True),
            sa.Column('portrait_path', sa.String(), nullable=True),
            sa.Column('token_path', sa.String(), nullable=True),
            sa.Column('pdf_path', sa.String(), nullable=True),
            sa.Column('tags', sa.Text(), nullable=True),
            sa.Column('habitat', sa.Text(), nullable=True),
            sa.Column('battle_profile', sa.Text(), nullable=True),
            sa.Column('phases', sa.Text(), nullable=True),
            sa.Column('variants', sa.Text(), nullable=True),
            sa.Column('share_status', sa.String(), nullable=True),
            sa.Column('created_at', sa.DateTime(), nullable=True),
            sa.ForeignKeyConstraint(['source_upload_id'], ['uploads.id'], ),
            sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
            sa.PrimaryKeyConstraint('id')
        )
    
    if not index_exists('creatures', 'ix_creatures_user_id'):
        op.create_index(op.f('ix_creatures_user_id'), 'creatures', ['user_id'], unique=False)
    
    # Create jobs table
    if 'jobs' not in existing_tables:
        op.create_table('jobs',
            sa.Column('id', sa.String(), nullable=False),
            sa.Column('user_id', sa.String(), nullable=True),
            sa.Column('upload_id', sa.String(), nullable=True),
            sa.Column('mode', sa.String(), nullable=True),
            sa.Column('alignment', sa.Float(), nullable=True),
            sa.Column('system', sa.String(), nullable=True),
            sa.Column('role', sa.String(), nullable=True),
            sa.Column('cr_value', sa.Float(), nullable=True),
            sa.Column('status', sa.String(), nullable=True),
            sa.Column('error', sa.Text(), nullable=True),
            sa.Column('creature_id', sa.String(), nullable=True),
            sa.Column('created_at', sa.DateTime(), nullable=True),
            sa.Column('updated_at', sa.DateTime(), nullable=True),
            sa.ForeignKeyConstraint(['creature_id'], ['creatures.id'], ),
            sa.ForeignKeyConstraint(['upload_id'], ['uploads.id'], ),
            sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
            sa.PrimaryKeyConstraint('id')
        )
    
    if not index_exists('jobs', 'ix_jobs_upload_id'):
        op.create_index(op.f('ix_jobs_upload_id'), 'jobs', ['upload_id'], unique=False)
    if not index_exists('jobs', 'ix_jobs_user_id'):
        op.create_index(op.f('ix_jobs_user_id'), 'jobs', ['user_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_jobs_user_id'), table_name='jobs')
    op.drop_index(op.f('ix_jobs_upload_id'), table_name='jobs')
    op.drop_table('jobs')
    op.drop_index(op.f('ix_creatures_user_id'), table_name='creatures')
    op.drop_table('creatures')
    op.drop_index(op.f('ix_uploads_user_id'), table_name='uploads')
    op.drop_table('uploads')
    op.drop_table('user_states')
    op.drop_table('users')
