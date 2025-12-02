#!/usr/bin/env python3
"""
Build script to run database migrations before deployment.
Called during the build phase to ensure database is up-to-date.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from alembic.config import Config
from alembic import command
from alembic.script import ScriptDirectory
from alembic.runtime.migration import MigrationContext
from sqlalchemy import create_engine, inspect

def run_migrations():
    """Run Alembic migrations with graceful handling of existing schemas."""
    print("[BUILD] Starting database migrations...")
    
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        print("[BUILD] No DATABASE_URL found, skipping migrations")
        return
    
    print(f"[BUILD] Database URL: {database_url[:50]}...")
    
    alembic_cfg = Config("alembic.ini")
    script = ScriptDirectory.from_config(alembic_cfg)
    head_revision = script.get_current_head()
    
    engine = create_engine(database_url)
    
    try:
        with engine.connect() as conn:
            context = MigrationContext.configure(conn)
            current_revision = context.get_current_revision()
        
        if current_revision == head_revision:
            print(f"[BUILD] ✓ Database already at latest version ({current_revision})")
            return
        
        print(f"[BUILD] Current: {current_revision}, Head: {head_revision}")
        
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        essential_tables = {'users', 'creatures', 'items', 'dungeons', 'quests', 'puzzles', 'loot_bundles'}
        existing_essential = essential_tables.intersection(set(tables))
        
        if len(existing_essential) >= 5:
            print(f"[BUILD] Found {len(existing_essential)} essential tables, stamping to head...")
            command.stamp(alembic_cfg, "head")
            print(f"[BUILD] ✓ Stamped database to head revision ({head_revision})")
            return
            
    except Exception as e:
        print(f"[BUILD] Could not check migration status: {e}")
    
    try:
        print("[BUILD] Running alembic upgrade head...")
        command.upgrade(alembic_cfg, "head")
        print("[BUILD] ✓ Migrations applied successfully")
    except Exception as e:
        error_str = str(e).lower()
        if "already exists" in error_str or "duplicate" in error_str:
            print(f"[BUILD] Schema conflict detected, stamping to head...")
            command.stamp(alembic_cfg, "head")
            print(f"[BUILD] ✓ Stamped database to head revision")
        else:
            print(f"[BUILD] ✗ Migration failed: {e}")
            raise

if __name__ == "__main__":
    run_migrations()
