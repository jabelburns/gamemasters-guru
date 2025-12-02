from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from starlette.middleware.base import BaseHTTPMiddleware
import time
import sys
import os
import traceback

from app.database import init_db
from app.routers import auth, uploads, generate, creatures, exports, merch, webhooks, beasts, advanced, admin, items, dungeons, loot, quests, puzzles, chaos, jobs, generators, campaigns, encounters, vtt_export, shops, chat, genre_engine, ai_generation, cloud_sync, sharing, characters
from app.config import settings
from app.utils.object_storage import ObjectStorageService, OBJECT_STORAGE_AVAILABLE

# Initialize database with migrations (with comprehensive error logging)
print("[STARTUP] Initializing application...")
print(f"[STARTUP] Object Storage Available: {OBJECT_STORAGE_AVAILABLE}")
if OBJECT_STORAGE_AVAILABLE:
    print("[STARTUP] ✓ Object Storage is enabled - images will persist across deployments")
else:
    print("[STARTUP] ⚠️  WARNING: Object Storage is NOT available - images will be lost on redeploy!")
    print("[STARTUP] This usually means replit-object-storage package is not installed")
try:
    init_db()
    print("[STARTUP] ✓ Database initialized successfully")
except Exception as e:
    error_msg = f"""
========== APPLICATION STARTUP FAILURE ==========
Failed during database initialization
Error Type: {type(e).__name__}
Error Message: {str(e)}

Full Traceback:
{traceback.format_exc()}
================================================
"""
    print(error_msg)
    sys.stderr.write(error_msg)
    print("[STARTUP] ✗ FATAL: Application cannot start")
    raise

app = FastAPI(title="GameMasters.guru API", version="1.32.0")

# Error logging middleware to catch ALL exceptions (including Pydantic validation errors)
class ErrorLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        try:
            response = await call_next(request)
            return response
        except Exception as e:
            # Log the FULL error including stack trace
            error_details = f"""
========== REQUEST ERROR ==========
Path: {request.url.path}
Method: {request.method}
Query Params: {dict(request.query_params)}
Error Type: {type(e).__name__}
Error Message: {str(e)}

Full Stack Trace:
{traceback.format_exc()}
===================================
"""
            print(error_details)
            sys.stderr.write(error_details)
            # Re-raise to let FastAPI handle the response
            raise

# Cache control middleware to prevent browser caching of HTML/JS
class NoCacheMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        # Apply no-cache headers to HTML responses to ensure latest UI code loads
        if request.url.path == "/" or request.url.path.endswith(".html"):
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"
        return response

app.add_middleware(ErrorLoggingMiddleware)  # Add error logging FIRST
app.add_middleware(NoCacheMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(uploads.router)
app.include_router(generate.router)
app.include_router(beasts.router)  # On-demand PDF generation
app.include_router(creatures.router)
app.include_router(items.router)  # Magic item generator
app.include_router(dungeons.router)  # Dungeon generator
app.include_router(loot.router)  # Loot generator
app.include_router(quests.router)  # Quest generator
app.include_router(puzzles.router)  # Puzzle generator
app.include_router(chaos.router)  # Chaos Button - random story twists
app.include_router(jobs.router)  # Generation job queue for background processing
app.include_router(generators.router)  # Theme-aware generators (NPC web, town, faction, etc.)
app.include_router(campaigns.router)  # Campaign/World Hub - organize all content
app.include_router(encounters.router)  # Encounter Runner - live combat sessions
app.include_router(vtt_export.router)  # VTT Export - Foundry/Roll20/Generic JSON exports
app.include_router(shops.router)  # Theme-aware shop generators (Blacksmith, Apothecary, Bookshop, etc.)
app.include_router(chat.router)  # Campaign Assistant Chat - AI Co-DM for real-time GM assistance
app.include_router(genre_engine.router)  # Genre Engine - unified themes, tag packs, and presets
app.include_router(ai_generation.router)  # AI-powered dynamic content generation
app.include_router(cloud_sync.router)  # Cloud Sync - cross-device state synchronization
app.include_router(sharing.router)  # Sharing - public share links for campaigns and entities
app.include_router(characters.router)  # Character generator - player character creation with QR sharing
app.include_router(advanced.router)  # Advanced features: evolution, summoning
app.include_router(admin.router)  # Admin maintenance endpoints
app.include_router(exports.router)
app.include_router(merch.router)
app.include_router(webhooks.router)

BASE_DIR = Path(__file__).resolve().parent.parent

Path(settings.EXPORT_DIR).mkdir(parents=True, exist_ok=True)
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)

app.mount("/static/exports", StaticFiles(directory=settings.EXPORT_DIR), name="static_exports")
app.mount("/static/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="static_uploads")
app.mount("/mascots", StaticFiles(directory=BASE_DIR / "frontend" / "mascots"), name="mascots")
app.mount("/js", StaticFiles(directory=BASE_DIR / "frontend" / "js"), name="js")
app.mount("/css", StaticFiles(directory=BASE_DIR / "frontend" / "css"), name="css")

# Object Storage image serving endpoint (supports both GET and HEAD for browser compatibility)
@app.api_route("/storage/{file_path:path}", methods=["GET", "HEAD"])
async def serve_from_storage(request: Request, file_path: str):
    """Serve images from Replit Object Storage for persistent cross-deployment access"""
    try:
        # Determine content type from file extension
        content_type = "image/png"
        if file_path.endswith(".jpg") or file_path.endswith(".jpeg"):
            content_type = "image/jpeg"
        elif file_path.endswith(".pdf"):
            content_type = "application/pdf"
        
        headers = {
            "Cache-Control": "public, max-age=31536000",  # 1 year cache
            "Content-Disposition": f"inline; filename={Path(file_path).name}"
        }
        
        # For HEAD requests, return headers only (no body)
        if request.method == "HEAD":
            return Response(
                content=b"",
                media_type=content_type,
                headers=headers
            )
        
        # For GET requests, download and return image
        storage = ObjectStorageService()
        image_bytes = storage.download_image(file_path)
        
        return Response(
            content=image_bytes,
            media_type=content_type,
            headers=headers
        )
    except Exception as e:
        print(f"[STORAGE] Failed to serve {file_path}: {e}")
        raise HTTPException(status_code=404, detail="Image not found in storage")

@app.get("/favicon.ico")
def favicon():
    """Serve favicon"""
    favicon_path = BASE_DIR / "frontend" / "favicon.ico"
    if favicon_path.exists():
        return FileResponse(favicon_path, media_type="image/x-icon")
    raise HTTPException(status_code=404, detail="Favicon not found")

@app.get("/", response_class=HTMLResponse)
def root():
    """Serve index.html with strong cache-busting via ETag based on file modification time"""
    index = BASE_DIR / "frontend" / "index.html"
    html_content = index.read_text()
    
    # Use file modification time as stable version identifier
    # This changes only when the file actually changes
    file_mtime = str(int(index.stat().st_mtime))
    
    # Insert version meta tag and comment to change HTML content
    # This ensures even same HTML gets a new hash when file is updated
    version_comment = f'<!-- Version: {file_mtime} - Cache-bust -->'
    html_content = html_content.replace(
        '</body>',
        f'{version_comment}\n</body>'
    )
    
    return HTMLResponse(
        content=html_content,
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0",
            "ETag": f'"{file_mtime}"',
            "X-App-Version": file_mtime
        }
    )

@app.get("/admin", response_class=HTMLResponse)
def admin_page():
    """Serve admin.html for maintenance operations"""
    admin_html = BASE_DIR / "frontend" / "admin.html"
    return HTMLResponse(content=admin_html.read_text())


@app.get("/gml/{secret_token}")
async def gml_redirect(secret_token: str, request: Request):
    """Redirect to auth router for Secret GM Link authentication"""
    from app.routers.auth import login_via_secret_gm_link
    from app.database import get_db as get_db_gen
    db = next(get_db_gen())
    try:
        return await login_via_secret_gm_link(request, secret_token, db)
    finally:
        db.close()


@app.get("/s/{slug}", response_class=HTMLResponse)
async def public_share_page(slug: str, request: Request):
    """
    Public share page for viewing shared campaigns and entities.
    Uses the same index.html but with a hash route for the share viewer.
    """
    index = BASE_DIR / "frontend" / "index.html"
    html_content = index.read_text()
    
    share_meta = f'''
    <meta name="robots" content="noindex">
    <meta property="og:title" content="Shared Content - GameMasters.guru">
    <meta property="og:description" content="View shared TTRPG content on GameMasters.guru">
    <meta property="og:type" content="website">
    <script>window.__SHARE_SLUG__ = "{slug}";</script>
'''
    html_content = html_content.replace('<head>', f'<head>\n{share_meta}')
    
    html_content = html_content.replace(
        '</body>',
        f'<!-- Share: {slug} -->\n</body>'
    )
    
    return HTMLResponse(
        content=html_content,
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0"
        }
    )

@app.get("/api/system/status")
def system_status():
    """Diagnostic endpoint to check Object Storage and package installation status"""
    import subprocess
    import sys
    
    # Check if replit-object-storage is installed
    try:
        import replit.object_storage
        replit_storage_installed = True
        replit_storage_version = getattr(replit.object_storage, '__version__', 'unknown')
    except ImportError:
        replit_storage_installed = False
        replit_storage_version = None
    
    # Get pip list to see all installed packages
    try:
        pip_list = subprocess.check_output([sys.executable, '-m', 'pip', 'list'], text=True)
        packages = [line.split()[0].lower() for line in pip_list.split('\n')[2:] if line.strip()]
    except:
        packages = []
    
    # Get Object Storage bucket info
    bucket_info = {
        "env_var": os.getenv("OBJECT_STORAGE_BUCKET", "not set"),
        "image_count": 0,
        "status": "not available"
    }
    
    if OBJECT_STORAGE_AVAILABLE:
        try:
            storage = ObjectStorageService()
            if storage.client is not None:
                objects = list(storage.client.list(prefix="exports/"))
                bucket_info["image_count"] = len(objects)
                bucket_info["status"] = "connected"
            else:
                bucket_info["status"] = "client initialization failed"
        except Exception as e:
            bucket_info["image_count"] = 0
            bucket_info["status"] = f"error: {str(e)}"
    
    return {
        "object_storage_available": OBJECT_STORAGE_AVAILABLE,
        "replit_storage_installed": replit_storage_installed,
        "replit_storage_version": replit_storage_version,
        "bucket_info": bucket_info,
        "python_version": sys.version,
        "installed_packages_count": len(packages),
        "key_packages": {
            "fastapi": "fastapi" in packages,
            "pillow": "pillow" in packages,
            "sqlalchemy": "sqlalchemy" in packages,
            "openai": "openai" in packages,
            "replit-object-storage": "replit.object_storage" in packages
        }
    }
