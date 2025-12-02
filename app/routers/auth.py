"""
Authentication router for GameMasters.guru.

Provides lightweight authentication via:
1. Magic Links (email-based, one-time-use tokens)
2. Secret GM Links (permanent, shareable login links)

Uses secure HttpOnly cookies for session management.
"""
from fastapi import APIRouter, Depends, HTTPException, Response, Request, Query
from fastapi.responses import RedirectResponse, HTMLResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, timedelta
import secrets
import hashlib
import os

from app.database import get_db
from app import models
from app.schemas import UserOut

router = APIRouter(prefix="/auth", tags=["auth"])

SESSION_COOKIE_NAME = "gmg_session"
SESSION_DURATION_DAYS = 30
MAGIC_LINK_EXPIRY_MINUTES = 15


def generate_token(length: int = 40) -> str:
    return secrets.token_urlsafe(length)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_session_cookie(response: Response, user_id: str, session_token: str):
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=f"{user_id}:{session_token}",
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=SESSION_DURATION_DAYS * 24 * 60 * 60
    )


def get_current_user_from_cookie(request: Request, db: Session) -> Optional[models.User]:
    cookie = request.cookies.get(SESSION_COOKIE_NAME)
    if not cookie or ":" not in cookie:
        return None
    
    try:
        user_id, session_token = cookie.split(":", 1)
        token_hash = hash_token(session_token)
        
        gm_session = db.query(models.GMSession).filter(
            models.GMSession.user_id == user_id,
            models.GMSession.session_token_hash == token_hash,
            models.GMSession.expires_at > datetime.utcnow()
        ).first()
        
        if not gm_session:
            return None
        
        gm_session.last_active_at = datetime.utcnow()
        db.commit()
        
        return gm_session.user
    except Exception:
        return None


def get_current_user_optional(request: Request, db: Session = Depends(get_db)) -> Optional[models.User]:
    return get_current_user_from_cookie(request, db)


def get_current_user_required(request: Request, db: Session = Depends(get_db)) -> models.User:
    user = get_current_user_from_cookie(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user


class MagicLinkRequest(BaseModel):
    email: EmailStr


class MagicLinkResponse(BaseModel):
    ok: bool
    message: str
    dev_link: Optional[str] = None


class VerifyTokenResponse(BaseModel):
    ok: bool
    message: str
    user_id: Optional[str] = None


class SecretGMLinkResponse(BaseModel):
    ok: bool
    secret_link: str
    user_id: str


class UserMeResponse(BaseModel):
    authenticated: bool
    user_id: Optional[str] = None
    email: Optional[str] = None
    display_name: Optional[str] = None
    auth_method: Optional[str] = None
    anonymous_id: Optional[str] = None
    created_at: Optional[str] = None
    last_login_at: Optional[str] = None


class LogoutResponse(BaseModel):
    ok: bool


@router.post("/anon", response_model=UserOut)
def create_anon(db: Session = Depends(get_db)):
    u = models.User()
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


@router.post("/request-magic-link", response_model=MagicLinkResponse)
async def request_magic_link(
    request: Request,
    data: MagicLinkRequest,
    db: Session = Depends(get_db)
):
    email = data.email.lower().strip()
    
    user = db.query(models.User).filter(models.User.email == email).first()
    
    if not user:
        user = models.User(
            email=email,
            anon=False
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    
    magic_token = generate_token(40)
    user.magic_token_hash = hash_token(magic_token)
    user.token_expires_at = datetime.utcnow() + timedelta(minutes=MAGIC_LINK_EXPIRY_MINUTES)
    db.commit()
    
    host = request.headers.get("host", "localhost:5000")
    protocol = "https" if "replit" in host or request.headers.get("x-forwarded-proto") == "https" else "http"
    verify_url = f"{protocol}://{host}/auth/verify?token={magic_token}&email={email}"
    
    print(f"\n{'='*60}")
    print(f"[AUTH] Magic Link for {email}:")
    print(f"[AUTH] {verify_url}")
    print(f"[AUTH] Expires in {MAGIC_LINK_EXPIRY_MINUTES} minutes")
    print(f"{'='*60}\n")
    
    is_dev = os.getenv("REPLIT_DEV_DOMAIN") or "localhost" in host
    
    return MagicLinkResponse(
        ok=True,
        message=f"Magic link sent to {email}. Check your email (or server logs in dev mode).",
        dev_link=verify_url if is_dev else None
    )


@router.get("/verify")
async def verify_magic_link(
    response: Response,
    request: Request,
    token: str = Query(...),
    email: str = Query(...),
    db: Session = Depends(get_db)
):
    email = email.lower().strip()
    token_hash = hash_token(token)
    
    user = db.query(models.User).filter(
        models.User.email == email,
        models.User.magic_token_hash == token_hash,
        models.User.token_expires_at > datetime.utcnow()
    ).first()
    
    if not user:
        return HTMLResponse(
            content="""
            <!DOCTYPE html>
            <html>
            <head><title>Link Expired</title>
            <style>body{font-family:sans-serif;text-align:center;padding:50px;}</style>
            </head>
            <body>
            <h1>Link Expired or Invalid</h1>
            <p>This magic link has expired or is invalid. Please request a new one.</p>
            <a href="/">Return to GameMasters.guru</a>
            </body>
            </html>
            """,
            status_code=400
        )
    
    user.magic_token_hash = None
    user.token_expires_at = None
    user.last_login_at = datetime.utcnow()
    
    session_token = generate_token(40)
    gm_session = models.GMSession(
        user_id=user.id,
        session_token_hash=hash_token(session_token),
        auth_method="magic_link",
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent", "")[:500],
        expires_at=datetime.utcnow() + timedelta(days=SESSION_DURATION_DAYS)
    )
    db.add(gm_session)
    db.commit()
    
    redirect_response = RedirectResponse(url="/#account", status_code=303)
    create_session_cookie(redirect_response, user.id, session_token)
    
    return redirect_response


@router.post("/create-secret-gm-link", response_model=SecretGMLinkResponse)
async def create_secret_gm_link(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    secret_token = generate_token(32)
    secret_token_hash = hash_token(secret_token)
    
    user = models.User(
        anon=False,
        secret_gm_token=secret_token_hash
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    session_token = generate_token(40)
    gm_session = models.GMSession(
        user_id=user.id,
        session_token_hash=hash_token(session_token),
        auth_method="secret_gm_link",
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent", "")[:500],
        expires_at=datetime.utcnow() + timedelta(days=SESSION_DURATION_DAYS)
    )
    db.add(gm_session)
    db.commit()
    
    host = request.headers.get("host", "localhost:5000")
    protocol = "https" if "replit" in host or request.headers.get("x-forwarded-proto") == "https" else "http"
    secret_link = f"{protocol}://{host}/gml/{secret_token}"
    
    create_session_cookie(response, user.id, session_token)
    
    return SecretGMLinkResponse(
        ok=True,
        secret_link=secret_link,
        user_id=user.id
    )


@router.get("/gml/{secret_token}")
async def login_via_secret_gm_link(
    request: Request,
    secret_token: str,
    db: Session = Depends(get_db)
):
    token_hash = hash_token(secret_token)
    
    user = db.query(models.User).filter(
        models.User.secret_gm_token == token_hash
    ).first()
    
    if not user:
        user = db.query(models.User).filter(
            models.User.secret_gm_token == secret_token
        ).first()
        
        if user:
            user.secret_gm_token = token_hash
            db.commit()
    
    if not user:
        return HTMLResponse(
            content="""
            <!DOCTYPE html>
            <html>
            <head><title>Invalid Link</title>
            <style>body{font-family:sans-serif;text-align:center;padding:50px;}</style>
            </head>
            <body>
            <h1>Invalid GM Link</h1>
            <p>This secret GM link is invalid or has been revoked.</p>
            <a href="/">Return to GameMasters.guru</a>
            </body>
            </html>
            """,
            status_code=404
        )
    
    user.last_login_at = datetime.utcnow()
    
    session_token = generate_token(40)
    gm_session = models.GMSession(
        user_id=user.id,
        session_token_hash=hash_token(session_token),
        auth_method="secret_gm_link",
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent", "")[:500],
        expires_at=datetime.utcnow() + timedelta(days=SESSION_DURATION_DAYS)
    )
    db.add(gm_session)
    db.commit()
    
    redirect_response = RedirectResponse(url="/#account", status_code=303)
    create_session_cookie(redirect_response, user.id, session_token)
    
    return redirect_response


@router.get("/me", response_model=UserMeResponse)
async def get_current_user_info(
    request: Request,
    db: Session = Depends(get_db)
):
    user = get_current_user_from_cookie(request, db)
    
    if not user:
        return UserMeResponse(
            authenticated=False,
            anonymous_id=None
        )
    
    cookie = request.cookies.get(SESSION_COOKIE_NAME)
    auth_method = None
    if cookie and ":" in cookie:
        user_id, session_token = cookie.split(":", 1)
        token_hash = hash_token(session_token)
        gm_session = db.query(models.GMSession).filter(
            models.GMSession.user_id == user_id,
            models.GMSession.session_token_hash == token_hash
        ).first()
        if gm_session:
            auth_method = gm_session.auth_method
    
    return UserMeResponse(
        authenticated=True,
        user_id=user.id,
        email=user.email,
        display_name=user.display_name,
        auth_method=auth_method,
        created_at=user.created_at.isoformat() if user.created_at else None,
        last_login_at=user.last_login_at.isoformat() if user.last_login_at else None
    )


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    cookie = request.cookies.get(SESSION_COOKIE_NAME)
    
    if cookie and ":" in cookie:
        try:
            user_id, session_token = cookie.split(":", 1)
            token_hash = hash_token(session_token)
            db.query(models.GMSession).filter(
                models.GMSession.user_id == user_id,
                models.GMSession.session_token_hash == token_hash
            ).delete()
            db.commit()
        except Exception:
            pass
    
    response.delete_cookie(SESSION_COOKIE_NAME)
    
    return LogoutResponse(ok=True)


@router.post("/revoke-secret-gm-link")
async def revoke_secret_gm_link(
    request: Request,
    db: Session = Depends(get_db)
):
    user = get_current_user_from_cookie(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    if not user.secret_gm_token:
        raise HTTPException(status_code=400, detail="No secret GM link to revoke")
    
    user.secret_gm_token = None
    db.commit()
    
    return {"ok": True, "message": "Secret GM link revoked"}


@router.post("/regenerate-secret-gm-link", response_model=SecretGMLinkResponse)
async def regenerate_secret_gm_link(
    request: Request,
    db: Session = Depends(get_db)
):
    user = get_current_user_from_cookie(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    new_token = generate_token(32)
    user.secret_gm_token = hash_token(new_token)
    db.commit()
    
    host = request.headers.get("host", "localhost:5000")
    protocol = "https" if "replit" in host or request.headers.get("x-forwarded-proto") == "https" else "http"
    secret_link = f"{protocol}://{host}/gml/{new_token}"
    
    return SecretGMLinkResponse(
        ok=True,
        secret_link=secret_link,
        user_id=user.id
    )


@router.post("/link-anonymous-state")
async def link_anonymous_state(
    request: Request,
    anonymous_user_id: str = Query(..., description="Anonymous userId from browser localStorage"),
    db: Session = Depends(get_db)
):
    user = get_current_user_from_cookie(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    anon_state = db.query(models.CloudState).filter(
        models.CloudState.user_id == anonymous_user_id
    ).first()
    
    if not anon_state:
        return {"ok": True, "message": "No anonymous state found to link", "linked": False}
    
    existing_state = db.query(models.CloudState).filter(
        models.CloudState.user_id == user.id
    ).first()
    
    if existing_state:
        return {
            "ok": True, 
            "message": "User already has cloud state. Anonymous state not linked.",
            "linked": False,
            "has_existing": True
        }
    
    anon_state.user_id = user.id
    db.commit()
    
    return {
        "ok": True,
        "message": "Anonymous state linked to your account",
        "linked": True,
        "old_user_id": anonymous_user_id,
        "new_user_id": user.id
    }
