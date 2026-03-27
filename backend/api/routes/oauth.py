# backend/api/routes/oauth.py
from datetime import datetime
from fastapi import APIRouter, Depends
from fastapi.responses import RedirectResponse
from google_auth_oauthlib.flow import Flow
from backend.config import get_settings
from backend.api.deps import get_db, require_auth
from sqlalchemy.orm import Session
from backend.models import Credential
from backend.crypto import encrypt

router = APIRouter(prefix="/api/oauth", tags=["oauth"])

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/drive.file",
]


def get_flow():
    settings = get_settings()
    return Flow.from_client_config(
        {
            "web": {
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [settings.google_redirect_uri],
            }
        },
        scopes=SCOPES,
        redirect_uri=settings.google_redirect_uri,
    )


@router.get("/google")
def start_google_oauth(_: str = Depends(require_auth)):
    flow = get_flow()
    auth_url, _ = flow.authorization_url(prompt="consent", access_type="offline")
    return RedirectResponse(auth_url)


@router.get("/google/callback")
def google_oauth_callback(code: str, db: Session = Depends(get_db)):
    settings = get_settings()
    flow = get_flow()
    flow.fetch_token(code=code)
    credentials = flow.credentials
    refresh_token = credentials.refresh_token
    if refresh_token:
        encrypted = encrypt(refresh_token, settings.app_secret_key)
        cred = Credential(
            key="GOOGLE_OAUTH_REFRESH_TOKEN",
            value=encrypted,
            status="configured",
            updated_at=datetime.utcnow(),
        )
        db.merge(cred)
        db.commit()
    return RedirectResponse("/settings?oauth=success")
