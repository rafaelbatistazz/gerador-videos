import httpx
import os
from pathlib import Path
from typing import Callable
from backend.config import get_settings


def should_skip_scene(narration: str) -> bool:
    """Check if scene should skip TTS generation (empty or whitespace-only narration)."""
    return not narration.strip()


def audio_filename(scene_index: int) -> str:
    """Generate standardized audio filename for a scene."""
    return f"audio_scene_{scene_index:02d}.mp3"


def run(
    scenes: list[dict], style: dict, job_dir: Path, log: Callable[[str], None]
) -> list[dict]:
    """
    Generate TTS audio for each scene using ElevenLabs API.

    Args:
        scenes: List of scene dictionaries with 'narration' key
        style: Style configuration with 'tts_voice_id' and optionally 'tts_model'
        job_dir: Directory to save audio files
        log: Logging function for progress updates

    Returns:
        Updated scenes list with 'audio_path' set for each scene
    """
    settings = get_settings()
    voice_id = style.get("tts_voice_id")

    if not voice_id:
        log("Estilo sem voz TTS configurada — pulando geração de áudio")
        for s in scenes:
            s["audio_path"] = None
        return scenes

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "xi-api-key": settings.elevenlabs_api_key,
        "Content-Type": "application/json",
    }

    for i, scene in enumerate(scenes, start=1):
        if should_skip_scene(scene.get("narration", "")):
            scene["audio_path"] = None
            log(f"Cena {i}: sem narração, áudio pulado")
            continue

        log(f"Gerando áudio TTS para cena {i}/{len(scenes)}...")
        payload = {
            "text": scene["narration"],
            "model_id": style.get("tts_model", "eleven_multilingual_v2"),
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
        }

        resp = httpx.post(url, json=payload, headers=headers, timeout=60)
        resp.raise_for_status()

        filename = audio_filename(i)
        audio_path = job_dir / filename
        audio_path.write_bytes(resp.content)
        scene["audio_path"] = str(audio_path)
        log(f"Cena {i}: áudio salvo ({len(resp.content) // 1024} KB)")

    return scenes
