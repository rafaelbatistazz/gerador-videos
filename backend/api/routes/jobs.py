# backend/api/routes/jobs.py
import asyncio
import json
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from backend.api.deps import get_db, require_auth
from backend.models import Job, JobLog
from backend.styles_loader import get_style

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


class JobCreate(BaseModel):
    style_id: str
    topic: str


def job_to_dict(job: Job) -> dict:
    return {
        "id": job.id,
        "style_id": job.style_id,
        "topic": job.topic,
        "status": job.status,
        "current_step": job.current_step,
        "progress": job.progress,
        "output_path": job.output_path,
        "youtube_url": job.youtube_url,
        "drive_url": job.drive_url,
        "error_message": job.error_message,
        "created_at": job.created_at.isoformat() if job.created_at else None,
        "updated_at": job.updated_at.isoformat() if job.updated_at else None,
    }


@router.post("")
def create_job(body: JobCreate, db: Session = Depends(get_db), _: str = Depends(require_auth)):
    style = get_style(body.style_id)
    if not style:
        raise HTTPException(status_code=400, detail=f"Estilo '{body.style_id}' não encontrado")
    job = Job(style_id=body.style_id, topic=body.topic)
    db.add(job)
    db.commit()
    db.refresh(job)
    try:
        from backend.workers.tasks import run_job_task
        run_job_task.delay(job.id)
    except Exception:
        pass  # Celery offline em testes
    return job_to_dict(job)


@router.get("")
def list_jobs(status: str = None, limit: int = 20,
              db: Session = Depends(get_db), _: str = Depends(require_auth)):
    q = db.query(Job).order_by(Job.created_at.desc())
    if status:
        q = q.filter(Job.status == status)
    return [job_to_dict(j) for j in q.limit(limit).all()]


@router.get("/{job_id}")
def get_job(job_id: str, db: Session = Depends(get_db), _: str = Depends(require_auth)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job não encontrado")
    return job_to_dict(job)


@router.get("/{job_id}/stream")
async def stream_job_logs(job_id: str, db: Session = Depends(get_db),
                          _: str = Depends(require_auth)):
    async def event_generator():
        last_id = 0
        yield f"data: {json.dumps({'event': 'connected', 'job_id': job_id})}\n\n"
        while True:
            logs = db.query(JobLog).filter(
                JobLog.job_id == job_id, JobLog.id > last_id
            ).order_by(JobLog.id).all()
            for log in logs:
                last_id = log.id
                payload = json.dumps({
                    "event": "log",
                    "step": log.step,
                    "message": log.message,
                    "level": log.level,
                    "timestamp": log.timestamp.isoformat(),
                })
                yield f"data: {payload}\n\n"
            job = db.get(Job, job_id)
            if job and job.status in ("done", "failed", "cancelled"):
                yield f"data: {json.dumps({'event': f'job_{job.status}', 'status': job.status})}\n\n"
                break
            await asyncio.sleep(2)
    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.post("/{job_id}/cancel")
def cancel_job(job_id: str, db: Session = Depends(get_db), _: str = Depends(require_auth)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job não encontrado")
    job.cancel_requested = True
    db.commit()
    return {"message": "Cancelamento solicitado"}


@router.post("/{job_id}/retry")
def retry_job(job_id: str, db: Session = Depends(get_db), _: str = Depends(require_auth)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job não encontrado")
    if job.status not in ("failed", "cancelled"):
        raise HTTPException(status_code=400, detail="Apenas jobs com status 'failed' ou 'cancelled' podem ser retentados")
    job.status = "pending"
    job.error_message = None
    job.cancel_requested = False
    db.commit()
    try:
        from backend.workers.tasks import run_job_task
        run_job_task.delay(job.id)
    except Exception:
        pass
    return {"message": "Job reenfileirado"}


@router.post("/{job_id}/upload")
def trigger_upload(job_id: str, db: Session = Depends(get_db), _: str = Depends(require_auth)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job não encontrado")
    if job.status != "done" or not job.output_path:
        raise HTTPException(status_code=400, detail="Job deve estar com status 'done' e ter vídeo final para upload")
    from backend.workers.tasks import run_upload_task
    run_upload_task.delay(job.id)
    return {"message": "Upload enfileirado"}
