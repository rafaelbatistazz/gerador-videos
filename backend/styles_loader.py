# backend/styles_loader.py
import json
from pathlib import Path
from functools import lru_cache
from typing import Optional

STYLES_DIR = Path(__file__).parent / "styles"

@lru_cache()
def load_all_styles() -> list[dict]:
    styles = []
    for path in sorted(STYLES_DIR.glob("*.json")):
        with open(path) as f:
            styles.append(json.load(f))
    return list(styles)

def get_style(style_id: str) -> Optional[dict]:
    for s in load_all_styles():
        if s["id"] == style_id:
            return s
    return None
