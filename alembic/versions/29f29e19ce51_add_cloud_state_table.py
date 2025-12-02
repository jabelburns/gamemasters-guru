"""add_cloud_state_table

Revision ID: 29f29e19ce51
Revises: c1a2b3c4d5e6
Create Date: 2025-11-29 23:20:59.525676

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '29f29e19ce51'
down_revision: Union[str, None] = 'c1a2b3c4d5e6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('cloud_states',
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('state_data', sa.Text(), nullable=False),
        sa.Column('version', sa.Integer(), nullable=True),
        sa.Column('last_updated_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('user_id')
    )
    op.create_index(op.f('ix_cloud_states_user_id'), 'cloud_states', ['user_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_cloud_states_user_id'), table_name='cloud_states')
    op.drop_table('cloud_states')
