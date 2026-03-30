import json
import logging
from typing import Callable
import google.generativeai as genai
from backend.config import get_settings

logger = logging.getLogger(__name__)

GEMINI_MODEL = "gemini-3.1-pro-preview"


def build_prompt(template: str, topic: str, scene_count: int, scene_duration_seconds: int) -> str:
    return template.format(
        topic=topic,
        scene_count=scene_count,
        scene_duration_seconds=scene_duration_seconds,
    )


def parse_script_output(raw: dict) -> list[dict]:
    if "scenes" not in raw:
        raise ValueError("Output do modelo não contém 'scenes'")
    scenes = raw["scenes"]
    result = []
    for s in scenes:
        result.append({
            "scene": s.get("scene", len(result) + 1),
            "narration": s.get("narration", ""),
            "visual_prompt": s.get("visual_prompt", ""),
        })
    return result


def run(style: dict, topic: str, log: Callable[[str], None]) -> list[dict]:
    settings = get_settings()
    prompt = build_prompt(
        style["script_prompt_template"],
        topic=topic,
        scene_count=style["scene_count"],
        scene_duration_seconds=style["scene_duration_seconds"],
    )
    log(f"Gerando roteiro com Gemini ({GEMINI_MODEL})...")
    genai.configure(api_key=settings.gemini_api_key)
    model = genai.GenerativeModel(
        model_name=GEMINI_MODEL,
        generation_config=genai.types.GenerationConfig(
            temperature=0.8,
            response_mime_type="application/json",
        ),
        system_instruction="Responda sempre em JSON válido com a chave 'scenes'.",
    )
    response = model.generate_content(prompt)
    raw = json.loads(response.text)
    scenes = parse_script_output(raw)
    log(f"Roteiro gerado: {len(scenes)} cenas")
    return scenes
