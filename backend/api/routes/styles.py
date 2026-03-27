# backend/api/routes/styles.py
from fastapi import APIRouter, Depends
from backend.styles_loader import load_all_styles
from backend.api.deps import require_auth

router = APIRouter(prefix="/api/styles", tags=["styles"])


@router.get("")
def list_styles(_: str = Depends(require_auth)):
    styles = load_all_styles()
    return [
        {
            "id": s["id"],
            "display_name": s["display_name"],
            "description": s["description"],
            "aspect_ratio": s["aspect_ratio"],
            "duration_target_seconds": s["duration_target_seconds"],
            "estimated_cost_usd": s.get("estimated_cost_usd", 0),
        }
        for s in styles
    ]
