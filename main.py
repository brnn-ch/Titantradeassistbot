"""NexusTrade backend — FastAPI application entrypoint.

Run locally:   uvicorn main:app --reload --port 8000
Then open:     http://localhost:8000

In production the static frontend is served by Firebase Hosting, which
rewrites /api/** and /auth/** to this service on Cloud Run. Serving the page
from FastAPI here is purely a convenience for local development.
"""

from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from starlette.middleware.sessions import SessionMiddleware

from auth.oauth import init_oauth
from auth.routes import api_router, oauth_router
from config import get_settings
from data.routes import router as data_router

logging.basicConfig(level=logging.INFO)

settings = get_settings()
PUBLIC_DIR = Path(__file__).parent / "public"
INDEX_FILE = PUBLIC_DIR / "index.html"          # landing page (served at /)
LOGIN_FILE = PUBLIC_DIR / "login.html"          # login/register/reset (served at /login)
DASHBOARD_FILE = PUBLIC_DIR / "dashboard.html"  # post-login panel (served at /dashboard)

app = FastAPI(title="NexusTrade Auth API", version="1.0.0")

# Session cookie is required by Authlib to hold the OAuth state between the
# redirect to Google and the callback.
# IMPORTANT: behind Firebase Hosting, the CDN strips every Set-Cookie header
# EXCEPT a cookie named exactly "__session". If we used any other name the
# OAuth state cookie would never reach the browser and the callback would fail
# with "mismatching_state". So the session cookie MUST be named "__session".
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    session_cookie="__session",
    same_site="lax",
    https_only=settings.is_production,
)

# Needed only when the frontend is served from a different origin (option B).
# With Firebase rewrites (option A) requests are same-origin and CORS is moot.
_allowed_origins = {settings.frontend_url, "http://localhost:8000", "http://127.0.0.1:8000"}
app.add_middleware(
    CORSMiddleware,
    allow_origins=sorted(_allowed_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_oauth()
app.include_router(api_router)
app.include_router(oauth_router)
app.include_router(data_router)


@app.get("/healthz", include_in_schema=False)
async def healthz():
    """Cloud Run health check."""
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
async def index():
    """Landing page (served locally; in production Firebase Hosting handles this)."""
    if INDEX_FILE.exists():
        return FileResponse(INDEX_FILE)
    return JSONResponse(
        {"service": "nexustrade-backend", "status": "ok", "docs": "/docs"}
    )


@app.get("/login", include_in_schema=False)
async def login_page():
    """Login/register/reset page (locally; in production Firebase serves /login)."""
    if LOGIN_FILE.exists():
        return FileResponse(LOGIN_FILE)
    return JSONResponse(
        {"service": "nexustrade-backend", "status": "ok", "docs": "/docs"}
    )


@app.get("/indicator-comments.json", include_in_schema=False)
async def indicator_comments():
    """Eğitici gösterge yorumları sözlüğü (statik şablon).

    Canlıda Firebase Hosting public/ altından servis eder; bu route yalnızca
    yerel geliştirme içindir (FastAPI public/ klasörünü statik mount etmez).
    """
    f = PUBLIC_DIR / "indicator-comments.json"
    if f.exists():
        return FileResponse(f, media_type="application/json")
    return JSONResponse({}, status_code=404)


@app.get("/dashboard", include_in_schema=False)
async def dashboard_page():
    """Post-login panel (locally; in production Firebase serves /dashboard).

    The login guard lives in the page itself (client-side token check).
    """
    if DASHBOARD_FILE.exists():
        return FileResponse(DASHBOARD_FILE)
    return JSONResponse(
        {"service": "nexustrade-backend", "status": "ok", "docs": "/docs"}
    )
