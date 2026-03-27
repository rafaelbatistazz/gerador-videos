# backend/pipeline/steps/upload.py
from pathlib import Path
from typing import Callable, Optional
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.credentials import Credentials
from backend.config import get_settings


def upload_to_youtube(video_path: str, title: str, tags: list[str],
                      creds: Credentials, log: Callable[[str], None]) -> str:
    log(f"Enviando para YouTube: {title}")
    youtube = build("youtube", "v3", credentials=creds)
    body = {
        "snippet": {"title": title, "tags": tags, "categoryId": "22"},
        "status": {"privacyStatus": "private"},
    }
    media = MediaFileUpload(video_path, mimetype="video/mp4", resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        _, response = request.next_chunk()
    video_id = response["id"]
    url = f"https://www.youtube.com/watch?v={video_id}"
    log(f"YouTube upload concluído: {url}")
    return url


def upload_to_drive(video_path: str, filename: str,
                    creds: Credentials, log: Callable[[str], None]) -> str:
    log(f"Enviando para Google Drive: {filename}")
    drive = build("drive", "v3", credentials=creds)
    media = MediaFileUpload(video_path, mimetype="video/mp4", resumable=True)
    file_meta = {"name": filename}
    result = drive.files().create(body=file_meta, media_body=media, fields="id,webViewLink").execute()
    url = result.get("webViewLink", "")
    log(f"Drive upload concluído: {url}")
    return url


def run(final_path: str, style: dict, topic: str, creds: Optional[Credentials],
        log: Callable[[str], None]) -> dict:
    if not creds:
        log("Credenciais Google não configuradas — upload pulado")
        return {}

    title = style.get("upload_title_template", "{title}").replace("{title}", topic)
    tags = style.get("upload_tags", [])
    filename = Path(final_path).name

    results = {}
    try:
        results["youtube_url"] = upload_to_youtube(final_path, title, tags, creds, log)
    except Exception as e:
        log(f"Erro no upload YouTube: {e}")

    try:
        results["drive_url"] = upload_to_drive(final_path, filename, creds, log)
    except Exception as e:
        log(f"Erro no upload Drive: {e}")

    return results
