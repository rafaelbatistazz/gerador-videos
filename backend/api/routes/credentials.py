# backend/api/routes/credentials.py
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from backend.api.deps import get_db, require_auth
from backend.models import Credential
from backend.crypto import encrypt, decrypt
from backend.config import get_settings

router = APIRouter(prefix="/api/credentials", tags=["credentials"])

REQUIRED_KEYS = [
    "OPENAI_API_KEY", "GEMINI_API_KEY", "ELEVENLABS_API_KEY",
    "KLING_API_KEY", "GOOGLE_OAUTH_REFRESH_TOKEN", "YOUTUBE_CHANNEL_ID",
]


class CredentialIn(BaseModel):
    key: str
    value: str


@router.get("")
def list_credentials(db: Session = Depends(get_db), _: str = Depends(require_auth)):
    existing = {c.key: c for c in db.query(Credential).all()}
    result = []
    for key in REQUIRED_KEYS:
        cred = existing.get(key)
        result.append({
            "key": key,
            "status": cred.status if cred else "missing",
            "updated_at": cred.updated_at.isoformat() if cred and cred.updated_at else None,
        })
    return result


@router.post("")
def set_credential(body: CredentialIn, db: Session = Depends(get_db), _: str = Depends(require_auth)):
    settings = get_settings()
    encrypted_value = encrypt(body.value, settings.app_secret_key)
    cred = Credential(
        key=body.key,
        value=encrypted_value,
        status="configured",
        updated_at=datetime.utcnow(),
    )
    db.merge(cred)
    db.commit()
    return {"key": body.key, "status": "configured"}


def get_credential_value(key: str, db: Session) -> Optional[str]:
    settings = get_settings()
    cred = db.get(Credential, key)
    if not cred or cred.status == "missing":
        return None
    return decrypt(cred.value, settings.app_secret_key)
