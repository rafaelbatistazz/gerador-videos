# backend/pipeline/runner.py
import json
import logging
import shutil
from datetime import datetime
from pathlib import Path
from sqlalchemy.orm import Session
from backend.models import Job, JobLog, JobArtifact
from backend.config import get_settings
from backend.styles_loader import get_style

logger = logging.getLogger(__name__)


def log_job(db: Session, job_id: str, step: str, message: str, level: str = "info"):
    entry = JobLog(job_id=job_id, step=step, message=message, level=level,
                   timestamp=datetime.utcnow())
    db.add(entry)
    db.commit()


def update_job(db: Session, job_id: str, **kwargs):
    job = db.get(Job, job_id)
    for k, v in kwargs.items():
        setattr(job, k, v)
    job.updated_at = datetime.utcnow()
    db.commit()


def check_disk_space(data_dir: str, min_gb: float = 2.0):
    stat = shutil.disk_usage(data_dir)
    free_gb = stat.free / (1024 ** 3)
    if free_gb < min_gb:
        raise RuntimeError(f"Espaço em disco insuficiente: {free_gb:.1f} GB livre (mínimo {min_gb} GB)")


def run_job(job_id: str, db: Session):
    settings = get_settings()
    job = db.get(Job, job_id)
    if not job:
        raise ValueError(f"Job {job_id} não encontrado")

    style = get_style(job.style_id)
    if not style:
        raise ValueError(f"Estilo '{job.style_id}' não encontrado")

    job_dir = Path(settings.data_dir) / "jobs" / job_id
    job_dir.mkdir(parents=True, exist_ok=True)

    def log(msg: str, level: str = "info"):
        log_job(db, job_id, job.current_step or "", msg, level)
        logger.info(f"[{job_id}] {msg}")

    def check_cancel():
        db.refresh(job)
        if job.cancel_requested:
            update_job(db, job_id, status="cancelled")
            raise InterruptedError("Job cancelado pelo usuário")

    try:
        check_disk_space(settings.data_dir)
        update_job(db, job_id, status="running", progress=0)

        # Step 1: generate_script
        check_cancel()
        update_job(db, job_id, current_step="generate_script", progress=5)
        log("Iniciando geração de roteiro...")
        from backend.pipeline.steps import generate_script
        scenes = generate_script.run(style, job.topic, log)
        script_path = job_dir / "script.json"
        script_path.write_text(json.dumps(scenes, ensure_ascii=False, indent=2))
        db.add(JobArtifact(job_id=job_id, step="generate_script", type="script", path=str(script_path)))
        db.commit()
        update_job(db, job_id, progress=15)

        # Step 2: generate_tts
        check_cancel()
        update_job(db, job_id, current_step="generate_tts", progress=15)
        log("Iniciando geração de áudio TTS...")
        from backend.pipeline.steps import generate_tts
        scenes = generate_tts.run(scenes, style, job_dir, log)
        update_job(db, job_id, progress=40)

        # Step 3: generate_scenes
        check_cancel()
        update_job(db, job_id, current_step="generate_scenes", progress=40)
        log("Iniciando geração de vídeos com Kling...")
        from backend.pipeline.steps import generate_scenes
        scenes = generate_scenes.run(scenes, style, job_dir, log)
        update_job(db, job_id, progress=90)

        # Step 4: assemble_video
        check_cancel()
        update_job(db, job_id, current_step="assemble_video", progress=90)
        log("Montando vídeo final com FFMPEG...")
        from backend.pipeline.steps import assemble_video
        final_path = assemble_video.run(scenes, style, job_dir, log)
        db.add(JobArtifact(job_id=job_id, step="assemble_video", type="final_video", path=final_path))
        db.commit()

        # Limpeza de artefatos intermediários
        for scene in scenes:
            for key in ("audio_path", "video_path"):
                p = scene.get(key)
                if p and Path(p).exists():
                    Path(p).unlink()
        log("Artefatos intermediários removidos")

        update_job(db, job_id, status="done", progress=100,
                   current_step=None, output_path=final_path)
        log("Job concluído com sucesso!")

    except InterruptedError:
        pass  # já atualizado para "cancelled"
    except Exception as e:
        error_msg = str(e)
        log(f"ERRO: {error_msg}", level="error")
        update_job(db, job_id, status="failed", error_message=error_msg)
        raise
