"""drop_encounter_user_fk

Revision ID: c1a2b3c4d5e6
Revises: bd93e476fa69
Create Date: 2025-11-27 22:10:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'c1a2b3c4d5e6'
down_revision: Union[str, None] = 'bd93e476fa69'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint('encounter_sessions_user_id_fkey', 'encounter_sessions', type_='foreignkey')


def downgrade() -> None:
    op.create_foreign_key('encounter_sessions_user_id_fkey', 'encounter_sessions', 'users', ['user_id'], ['id'])
