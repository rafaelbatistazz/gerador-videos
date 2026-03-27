import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import DeclarativeBase, relationship

class Base(DeclarativeBase):
    pass

class Job(Base):
    __tablename__ = "jobs"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    style_id = Column(String, nullable=False)
    topic = Column(String, nullable=False)
    status = Column(String, default="pending")
    current_step = Column(String, nullable=True)
    progress = Column(Integer, default=0)
    output_path = Column(String, nullable=True)
    youtube_url = Column(String, nullable=True)
    drive_url = Column(String, nullable=True)
    error_message = Column(Text, nullable=True)
    cancel_requested = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    logs = relationship("JobLog", back_populates="job", cascade="all, delete-orphan")
    artifacts = relationship("JobArtifact", back_populates="job", cascade="all, delete-orphan")

class JobLog(Base):
    __tablename__ = "job_logs"
    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=False, index=True)
    step = Column(String, nullable=True)
    message = Column(Text, nullable=False)
    level = Column(String, default="info")
    timestamp = Column(DateTime, default=datetime.utcnow)
    job = relationship("Job", back_populates="logs")

class JobArtifact(Base):
    __tablename__ = "job_artifacts"
    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=False, index=True)
    step = Column(String, nullable=False)
    type = Column(String, nullable=False)
    path = Column(String, nullable=False)
    metadata_ = Column("metadata", Text, nullable=True)
    job = relationship("Job", back_populates="artifacts")

class Credential(Base):
    __tablename__ = "credentials"
    key = Column(String, primary_key=True)
    value = Column(Text, nullable=True)
    status = Column(String, default="missing", nullable=False, server_default="missing")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
