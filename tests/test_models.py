import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from backend.models import Base, Job, JobLog, JobArtifact, Credential

@pytest.fixture
def db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session

def test_create_job(db):
    job = Job(id="test-uuid", style_id="horror", topic="Assombração na floresta")
    db.add(job)
    db.commit()
    result = db.get(Job, "test-uuid")
    assert result.topic == "Assombração na floresta"
    assert result.status == "pending"
    assert result.cancel_requested == False

def test_job_log(db):
    job = Job(id="j1", style_id="horror", topic="test")
    db.add(job)
    log = JobLog(job_id="j1", step="generate_script", message="Iniciando...", level="info")
    db.add(log)
    db.commit()
    assert db.query(JobLog).filter_by(job_id="j1").count() == 1

def test_credential_upsert(db):
    cred = Credential(key="OPENAI_API_KEY", value="encrypted_val", status="configured")
    db.merge(cred)
    db.commit()
    assert db.get(Credential, "OPENAI_API_KEY").status == "configured"
