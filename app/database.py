from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.config import settings

def create_db_engine():
    """Create database engine with appropriate settings for Neon serverless PostgreSQL"""
    if settings.DATABASE_URL.startswith("sqlite"):
        return create_engine(
            settings.DATABASE_URL,
            connect_args={"check_same_thread": False}
        )
    else:
        # PostgreSQL/Neon serverless: Conservative pooling to avoid connection limits
        # Neon has connection limits and auto-suspends, so we use minimal pooling
        return create_engine(
            settings.DATABASE_URL,
            pool_pre_ping=True,      # Test connections before using them (handles Neon sleep)
            pool_recycle=120,        # Recycle connections after 2 minutes (before Neon timeout)
            pool_size=2,             # Minimal pool size for serverless
            max_overflow=3,          # Allow few overflow connections
            pool_timeout=30,         # Wait max 30 seconds for a connection
            connect_args={
                "connect_timeout": 10,
                "keepalives": 1,
                "keepalives_idle": 30,
                "keepalives_interval": 10,
                "keepalives_count": 5,
                "options": "-c statement_timeout=30000",  # 30 second query timeout
            }
        )

# Create initial engine for migrations and app startup
engine = create_db_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """
    Initialize database using Alembic migrations.
    In deployment: Migrations run during build phase, so startup just validates.
    In development: Migrations run here with retry logic.
    
    This function is optimized for fast startup:
    1. If already at head, return immediately
    2. If tables exist but version mismatch, stamp to head (assume build ran migrations)
    3. Otherwise run migrations with retry logic
    """
    global engine, SessionLocal
    import sys
    import traceback
    from alembic.config import Config
    from alembic import command
    from alembic.script import ScriptDirectory
    from alembic.runtime.migration import MigrationContext
    import os
    
    print("[DATABASE] Starting database initialization...")
    import re
    masked_url = re.sub(r'://([^:]+):([^@]+)@', r'://\1:***@', settings.DATABASE_URL)
    print(f"[DATABASE] Database URL: {masked_url[:60]}...")
    
    # Verify alembic.ini exists
    if not os.path.exists("alembic.ini"):
        error_msg = "alembic.ini not found. Alembic migrations are required."
        print(f"[DATABASE] ✗ FATAL: {error_msg}")
        sys.stderr.write(f"[DATABASE] ✗ FATAL: {error_msg}\n")
        raise FileNotFoundError(error_msg)
    
    print("[DATABASE] alembic.ini found, checking database state...")
    
    alembic_cfg = Config("alembic.ini")
    script = ScriptDirectory.from_config(alembic_cfg)
    head_revision = script.get_current_head()
    
    # Check current migration state
    try:
        with engine.connect() as conn:
            context = MigrationContext.configure(conn)
            current_revision = context.get_current_revision()
        
        if current_revision == head_revision:
            print(f"[DATABASE] ✓ Database already at latest version ({current_revision})")
            print("[DATABASE] ✓ Database ready for API requests")
            return
        
        print(f"[DATABASE] Current: {current_revision}, Head: {head_revision}")
        
        # Check if essential tables exist (indicates migrations were applied)
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        essential_tables = {'users', 'creatures', 'items', 'dungeons', 'quests', 'puzzles', 'loot_bundles'}
        existing_essential = essential_tables.intersection(set(tables))
        
        if len(existing_essential) >= 5:
            # Tables exist but version mismatch - likely deployed with newer schema
            # Use stamp to mark as current without running migrations
            print(f"[DATABASE] Found {len(existing_essential)} essential tables, stamping to head...")
            try:
                command.stamp(alembic_cfg, "head")
                print(f"[DATABASE] ✓ Stamped database to head revision ({head_revision})")
                print("[DATABASE] ✓ Database ready for API requests")
                return
            except Exception as stamp_error:
                print(f"[DATABASE] Stamp failed: {stamp_error}, will try upgrade...")
        else:
            print(f"[DATABASE] Only {len(existing_essential)} essential tables found, running migrations...")
            
    except Exception as e:
        print(f"[DATABASE] Could not check migration status: {e}, running migrations...")
    
    # Run Alembic migrations with retry logic for connection issues
    max_retries = 3
    retry_delay = 2
    last_error = None
    
    for attempt in range(1, max_retries + 1):
        try:
            print(f"[DATABASE] Running 'alembic upgrade head' (attempt {attempt}/{max_retries})...")
            command.upgrade(alembic_cfg, "head")
            print("[DATABASE] ✓ Migrations applied successfully via Alembic")
            break  # Success - exit retry loop
        except Exception as e:
            last_error = e
            error_type = type(e).__name__
            error_str = str(e).lower()
            
            # Check for "already exists" errors - safe to stamp and continue
            if "already exists" in error_str or "duplicate" in error_str:
                print(f"[DATABASE] Schema conflict detected (table/column exists), stamping to head...")
                try:
                    command.stamp(alembic_cfg, "head")
                    print(f"[DATABASE] ✓ Stamped database to head revision ({head_revision})")
                    print("[DATABASE] ✓ Database ready for API requests")
                    return
                except Exception as stamp_error:
                    print(f"[DATABASE] Stamp after conflict failed: {stamp_error}")
                    raise e
            
            # Check if this is a connection error we should retry
            is_connection_error = any([
                "ssl" in error_str,
                "eof" in error_str,
                "connection" in error_str,
                "timeout" in error_str,
            ])
            
            if is_connection_error and attempt < max_retries:
                print(f"[DATABASE] Connection error on attempt {attempt}: {error_type}")
                print(f"[DATABASE] Retrying in {retry_delay} seconds...")
                import time
                time.sleep(retry_delay)
                retry_delay *= 2  # Exponential backoff
                continue
            else:
                # Not a connection error, or final attempt - raise it
                raise
    else:
        # All retries exhausted
        e = last_error
        # Comprehensive error logging for production debugging (mask credentials)
        masked_url = re.sub(r'://([^:]+):([^@]+)@', r'://\1:***@', settings.DATABASE_URL)
        error_details = f"""
========== DATABASE MIGRATION FAILURE ==========
Error Type: {type(e).__name__}
Error Message: {str(e)}
Database URL: {masked_url[:60]}...

Full Traceback:
{traceback.format_exc()}

Diagnostic Commands:
- Run 'alembic current' to see current migration version
- Run 'alembic upgrade head' manually to see detailed error
- Check database connection and permissions
================================================
"""
        print(f"[DATABASE] ✗ FATAL: Migration failed")
        print(error_details)
        sys.stderr.write(error_details)
        
        # Raise with clear error message
        raise RuntimeError(f"Database migration failed: {type(e).__name__}: {str(e)}") from e
    
    # Migration complete - connection pool is ready for API requests
    print("[DATABASE] ✓ Database ready for API requests")
