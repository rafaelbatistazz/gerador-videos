import json
import logging
from typing import Callable
from openai import OpenAI
from backend.config import get_settings

logger = logging.getLogger(__name__)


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
    log("Gerando roteiro com OpenAI...")
    client = OpenAI(api_key=settings.openai_api_key)
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "Responda sempre em JSON válido com a chave 'scenes'."},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.8,
    )
    raw = json.loads(response.choices[0].message.content)
    scenes = parse_script_output(raw)
    log(f"Roteiro gerado: {len(scenes)} cenas")
    return scenes
