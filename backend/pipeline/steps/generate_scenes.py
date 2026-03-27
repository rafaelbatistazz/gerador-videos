# backend/pipeline/steps/generate_scenes.py
import httpx
import time
from pathlib import Path
from typing import Callable
from backend.config import get_settings
import jwt as pyjwt

KLING_API_BASE = "https://api.klingai.com/v1"


def _kling_jwt_token(access_key: str, secret_key: str) -> str:
    now = int(time.time())
    payload = {"iss": access_key, "exp": now + 1800, "nbf": now - 5}
    return pyjwt.encode(payload, secret_key, algorithm="HS256")


def build_kling_prompt(visual_prompt: str, suffix: str) -> str:
    if suffix:
        return f"{visual_prompt}, {suffix}"
    return visual_prompt


def scene_video_filename(scene_index: int) -> str:
    return f"scene_{scene_index:02d}.mp4"


def poll_kling_job(task_id: str, api_key: str, timeout_seconds: float = 180, poll_interval: float = 10) -> str:
    """Polls Kling until task is done. Returns video URL."""
    settings = get_settings()
    token = _kling_jwt_token(settings.kling_access_key, settings.kling_secret_key)
    headers = {"Authorization": f"Bearer {token}"}
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        resp = httpx.get(f"{KLING_API_BASE}/videos/text2video/{task_id}", headers=headers, timeout=30)
        resp.raise_for_status()
        data = resp.json().get("data", {})
        status = data.get("task_status")
        if status == "succeed":
            works = data.get("task_result", {}).get("videos", [])
            if works:
                return works[0]["url"]
            raise RuntimeError("Kling retornou succeed mas sem URL de vídeo")
        if status == "failed":
            raise RuntimeError(f"Kling falhou: {data.get('task_status_msg', 'erro desconhecido')}")
        time.sleep(poll_interval)
    raise TimeoutError(f"Kling timeout após {timeout_seconds}s para task {task_id}")


def submit_kling_job(prompt: str, duration: int, aspect_ratio: str, api_key: str) -> str:
    """Submits a Kling text2video job. Returns task_id."""
    settings = get_settings()
    token = _kling_jwt_token(settings.kling_access_key, settings.kling_secret_key)
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "model_name": "kling-v1",
        "prompt": prompt,
        "duration": str(min(duration, 10)),
        "aspect_ratio": aspect_ratio,
    }
    resp = httpx.post(f"{KLING_API_BASE}/videos/text2video", json=payload, headers=headers, timeout=30)
    resp.raise_for_status()
    task_id = resp.json()["data"]["task_id"]
    return task_id


def run(scenes: list[dict], style: dict, job_dir: Path, log: Callable[[str], None]) -> list[dict]:
    settings = get_settings()
    api_key = settings.kling_api_key
    aspect_ratio = style.get("aspect_ratio", "16:9")
    scene_duration = style.get("scene_duration_seconds", 8)
    suffix = style.get("kling_prompt_suffix", "")
    timeout = style.get("kling_timeout_seconds", 180)

    for i, scene in enumerate(scenes, start=1):
        log(f"Enviando cena {i}/{len(scenes)} para Kling...")
        prompt = build_kling_prompt(scene.get("visual_prompt", "cinematic scene"), suffix)
        task_id = submit_kling_job(prompt, scene_duration, aspect_ratio, api_key)
        log(f"Cena {i}: task_id={task_id}, aguardando...")
        video_url = poll_kling_job(task_id, api_key, timeout_seconds=timeout)
        log(f"Cena {i}: Kling concluído, baixando vídeo...")

        filename = scene_video_filename(i)
        video_path = job_dir / filename
        with httpx.stream("GET", video_url, timeout=120) as r:
            r.raise_for_status()
            with open(video_path, "wb") as f:
                for chunk in r.iter_bytes():
                    f.write(chunk)

        scene["video_path"] = str(video_path)
        log(f"Cena {i}: vídeo salvo ({video_path.stat().st_size // (1024 * 1024)} MB)")

    return scenes
