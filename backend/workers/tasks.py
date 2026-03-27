# backend/workers/tasks.py
from backend.workers.celery_app import celery_app
from backend.database import SessionLocal
from backend.pipeline.runner import run_job


@celery_app.task(bind=True, name="run_job_task", max_retries=0)
def run_job_task(self, job_id: str):
    with SessionLocal() as db:
        run_job(job_id, db)


@celery_app.task(bind=True, name="run_upload_task", max_retries=0)
def run_upload_task(self, job_id: str):
    from backend.models import Job
    from backend.pipeline.steps.upload import run as upload_run
    from backend.styles_loader import get_style
    from backend.api.routes.credentials import get_credential_value
    from google.oauth2.credentials import Credentials
    from backend.config import get_settings
    settings = get_settings()

    with SessionLocal() as db:
        job = db.get(Job, job_id)
        style = get_style(job.style_id)
        refresh_token = get_credential_value("GOOGLE_OAUTH_REFRESH_TOKEN", db)
        creds = None
        if refresh_token:
            creds = Credentials(
                token=None,
                refresh_token=refresh_token,
                token_uri="https://oauth2.googleapis.com/token",
                client_id=settings.google_client_id,
                client_secret=settings.google_client_secret,
            )

        def log(msg):
            pass  # logs simplificados no upload task

        results = upload_run(job.output_path, style, job.topic, creds, log)
        if results.get("youtube_url"):
            job.youtube_url = results["youtube_url"]
        if results.get("drive_url"):
            job.drive_url = results["drive_url"]
        db.commit()
