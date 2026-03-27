from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.config import get_settings

def get_engine():
    settings = get_settings()
    import os
    os.makedirs(settings.data_dir, exist_ok=True)
    db_path = f"{settings.data_dir}/gerador.db"
    return create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})

engine = get_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
