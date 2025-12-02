"""add campaign model and campaign_id to all entities

Revision ID: d289ed23f994
Revises: 1380a9e556cd
Create Date: 2025-11-27 08:58:56.417693

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd289ed23f994'
down_revision: Union[str, None] = '1380a9e556cd'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('campaigns',
    sa.Column('id', sa.String(), nullable=False),
    sa.Column('user_id', sa.String(), nullable=True),
    sa.Column('name', sa.String(), nullable=False),
    sa.Column('system', sa.String(), nullable=True),
    sa.Column('theme', sa.String(), nullable=True),
    sa.Column('description', sa.Text(), nullable=True),
    sa.Column('world_notes', sa.Text(), nullable=True),
    sa.Column('created_at', sa.DateTime(), nullable=True),
    sa.Column('updated_at', sa.DateTime(), nullable=True),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_campaigns_user_id'), 'campaigns', ['user_id'], unique=False)
    
    op.add_column('bosses', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_bosses_campaign_id'), 'bosses', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_bosses_campaign_id', 'bosses', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('calendars', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_calendars_campaign_id'), 'calendars', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_calendars_campaign_id', 'calendars', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('creature_templates', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_creature_templates_campaign_id'), 'creature_templates', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_creature_templates_campaign_id', 'creature_templates', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('creatures', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_creatures_campaign_id'), 'creatures', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_creatures_campaign_id', 'creatures', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('d100_tables', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_d100_tables_campaign_id'), 'd100_tables', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_d100_tables_campaign_id', 'd100_tables', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('dungeon_rooms', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_dungeon_rooms_campaign_id'), 'dungeon_rooms', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_dungeon_rooms_campaign_id', 'dungeon_rooms', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('dungeons', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_dungeons_campaign_id'), 'dungeons', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_dungeons_campaign_id', 'dungeons', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('encounter_packs', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_encounter_packs_campaign_id'), 'encounter_packs', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_encounter_packs_campaign_id', 'encounter_packs', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('factions', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_factions_campaign_id'), 'factions', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_factions_campaign_id', 'factions', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('full_quest_outlines', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_full_quest_outlines_campaign_id'), 'full_quest_outlines', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_full_quest_outlines_campaign_id', 'full_quest_outlines', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('items', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_items_campaign_id'), 'items', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_items_campaign_id', 'items', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('loot_bundles', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_loot_bundles_campaign_id'), 'loot_bundles', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_loot_bundles_campaign_id', 'loot_bundles', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('magic_shops', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_magic_shops_campaign_id'), 'magic_shops', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_magic_shops_campaign_id', 'magic_shops', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('map_sketches', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_map_sketches_campaign_id'), 'map_sketches', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_map_sketches_campaign_id', 'map_sketches', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('npc_webs', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_npc_webs_campaign_id'), 'npc_webs', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_npc_webs_campaign_id', 'npc_webs', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('puzzles', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_puzzles_campaign_id'), 'puzzles', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_puzzles_campaign_id', 'puzzles', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('quests', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_quests_campaign_id'), 'quests', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_quests_campaign_id', 'quests', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('spells', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_spells_campaign_id'), 'spells', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_spells_campaign_id', 'spells', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('taverns', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_taverns_campaign_id'), 'taverns', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_taverns_campaign_id', 'taverns', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    
    op.add_column('town_hubs', sa.Column('campaign_id', sa.String(), nullable=True))
    op.create_index(op.f('ix_town_hubs_campaign_id'), 'town_hubs', ['campaign_id'], unique=False)
    op.create_foreign_key('fk_town_hubs_campaign_id', 'town_hubs', 'campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')


def downgrade() -> None:
    op.drop_constraint('fk_town_hubs_campaign_id', 'town_hubs', type_='foreignkey')
    op.drop_index(op.f('ix_town_hubs_campaign_id'), table_name='town_hubs')
    op.drop_column('town_hubs', 'campaign_id')
    
    op.drop_constraint('fk_taverns_campaign_id', 'taverns', type_='foreignkey')
    op.drop_index(op.f('ix_taverns_campaign_id'), table_name='taverns')
    op.drop_column('taverns', 'campaign_id')
    
    op.drop_constraint('fk_spells_campaign_id', 'spells', type_='foreignkey')
    op.drop_index(op.f('ix_spells_campaign_id'), table_name='spells')
    op.drop_column('spells', 'campaign_id')
    
    op.drop_constraint('fk_quests_campaign_id', 'quests', type_='foreignkey')
    op.drop_index(op.f('ix_quests_campaign_id'), table_name='quests')
    op.drop_column('quests', 'campaign_id')
    
    op.drop_constraint('fk_puzzles_campaign_id', 'puzzles', type_='foreignkey')
    op.drop_index(op.f('ix_puzzles_campaign_id'), table_name='puzzles')
    op.drop_column('puzzles', 'campaign_id')
    
    op.drop_constraint('fk_npc_webs_campaign_id', 'npc_webs', type_='foreignkey')
    op.drop_index(op.f('ix_npc_webs_campaign_id'), table_name='npc_webs')
    op.drop_column('npc_webs', 'campaign_id')
    
    op.drop_constraint('fk_map_sketches_campaign_id', 'map_sketches', type_='foreignkey')
    op.drop_index(op.f('ix_map_sketches_campaign_id'), table_name='map_sketches')
    op.drop_column('map_sketches', 'campaign_id')
    
    op.drop_constraint('fk_magic_shops_campaign_id', 'magic_shops', type_='foreignkey')
    op.drop_index(op.f('ix_magic_shops_campaign_id'), table_name='magic_shops')
    op.drop_column('magic_shops', 'campaign_id')
    
    op.drop_constraint('fk_loot_bundles_campaign_id', 'loot_bundles', type_='foreignkey')
    op.drop_index(op.f('ix_loot_bundles_campaign_id'), table_name='loot_bundles')
    op.drop_column('loot_bundles', 'campaign_id')
    
    op.drop_constraint('fk_items_campaign_id', 'items', type_='foreignkey')
    op.drop_index(op.f('ix_items_campaign_id'), table_name='items')
    op.drop_column('items', 'campaign_id')
    
    op.drop_constraint('fk_full_quest_outlines_campaign_id', 'full_quest_outlines', type_='foreignkey')
    op.drop_index(op.f('ix_full_quest_outlines_campaign_id'), table_name='full_quest_outlines')
    op.drop_column('full_quest_outlines', 'campaign_id')
    
    op.drop_constraint('fk_factions_campaign_id', 'factions', type_='foreignkey')
    op.drop_index(op.f('ix_factions_campaign_id'), table_name='factions')
    op.drop_column('factions', 'campaign_id')
    
    op.drop_constraint('fk_encounter_packs_campaign_id', 'encounter_packs', type_='foreignkey')
    op.drop_index(op.f('ix_encounter_packs_campaign_id'), table_name='encounter_packs')
    op.drop_column('encounter_packs', 'campaign_id')
    
    op.drop_constraint('fk_dungeons_campaign_id', 'dungeons', type_='foreignkey')
    op.drop_index(op.f('ix_dungeons_campaign_id'), table_name='dungeons')
    op.drop_column('dungeons', 'campaign_id')
    
    op.drop_constraint('fk_dungeon_rooms_campaign_id', 'dungeon_rooms', type_='foreignkey')
    op.drop_index(op.f('ix_dungeon_rooms_campaign_id'), table_name='dungeon_rooms')
    op.drop_column('dungeon_rooms', 'campaign_id')
    
    op.drop_constraint('fk_d100_tables_campaign_id', 'd100_tables', type_='foreignkey')
    op.drop_index(op.f('ix_d100_tables_campaign_id'), table_name='d100_tables')
    op.drop_column('d100_tables', 'campaign_id')
    
    op.drop_constraint('fk_creatures_campaign_id', 'creatures', type_='foreignkey')
    op.drop_index(op.f('ix_creatures_campaign_id'), table_name='creatures')
    op.drop_column('creatures', 'campaign_id')
    
    op.drop_constraint('fk_creature_templates_campaign_id', 'creature_templates', type_='foreignkey')
    op.drop_index(op.f('ix_creature_templates_campaign_id'), table_name='creature_templates')
    op.drop_column('creature_templates', 'campaign_id')
    
    op.drop_constraint('fk_calendars_campaign_id', 'calendars', type_='foreignkey')
    op.drop_index(op.f('ix_calendars_campaign_id'), table_name='calendars')
    op.drop_column('calendars', 'campaign_id')
    
    op.drop_constraint('fk_bosses_campaign_id', 'bosses', type_='foreignkey')
    op.drop_index(op.f('ix_bosses_campaign_id'), table_name='bosses')
    op.drop_column('bosses', 'campaign_id')
    
    op.drop_index(op.f('ix_campaigns_user_id'), table_name='campaigns')
    op.drop_table('campaigns')
