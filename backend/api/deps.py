# backend/api/deps.py
from backend.database import get_db
from backend.auth import require_auth

__all__ = ["get_db", "require_auth"]
