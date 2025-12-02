"""add_encounter_runner_models

Revision ID: bd93e476fa69
Revises: d289ed23f994
Create Date: 2025-11-27 16:28:57.663046

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'bd93e476fa69'
down_revision: Union[str, None] = 'd289ed23f994'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create encounter_sessions table
    op.create_table('encounter_sessions',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=True),
        sa.Column('campaign_id', sa.String(), nullable=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('system', sa.String(), nullable=True),
        sa.Column('status', sa.String(), nullable=True),
        sa.Column('current_round', sa.Integer(), nullable=True),
        sa.Column('current_turn_index', sa.Integer(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('environment', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['campaign_id'], ['campaigns.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_encounter_sessions_campaign_id'), 'encounter_sessions', ['campaign_id'], unique=False)
    op.create_index(op.f('ix_encounter_sessions_user_id'), 'encounter_sessions', ['user_id'], unique=False)
    
    # Create encounter_participants table
    op.create_table('encounter_participants',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('session_id', sa.String(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('participant_type', sa.String(), nullable=True),
        sa.Column('creature_id', sa.String(), nullable=True),
        sa.Column('initiative', sa.Integer(), nullable=True),
        sa.Column('initiative_modifier', sa.Integer(), nullable=True),
        sa.Column('max_hp', sa.Integer(), nullable=True),
        sa.Column('current_hp', sa.Integer(), nullable=True),
        sa.Column('temp_hp', sa.Integer(), nullable=True),
        sa.Column('ac', sa.Integer(), nullable=True),
        sa.Column('conditions', sa.Text(), nullable=True),
        sa.Column('concentration', sa.String(), nullable=True),
        sa.Column('death_saves_success', sa.Integer(), nullable=True),
        sa.Column('death_saves_failure', sa.Integer(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('sort_order', sa.Integer(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['creature_id'], ['creatures.id'], ),
        sa.ForeignKeyConstraint(['session_id'], ['encounter_sessions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_encounter_participants_session_id'), 'encounter_participants', ['session_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_encounter_participants_session_id'), table_name='encounter_participants')
    op.drop_table('encounter_participants')
    op.drop_index(op.f('ix_encounter_sessions_user_id'), table_name='encounter_sessions')
    op.drop_index(op.f('ix_encounter_sessions_campaign_id'), table_name='encounter_sessions')
    op.drop_table('encounter_sessions')
