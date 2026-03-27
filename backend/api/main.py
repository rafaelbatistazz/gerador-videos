# backend/api/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from backend.database import engine
from backend.models import Base


def create_app() -> FastAPI:
    # Criar tabelas
    Base.metadata.create_all(bind=engine)

    app = FastAPI(title="Gerador de Vídeos", version="1.0.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    from backend.api.routes import jobs, styles, credentials, oauth
    app.include_router(jobs.router)
    app.include_router(styles.router)
    app.include_router(credentials.router)
    app.include_router(oauth.router)

    # Servir frontend buildado (produção)
    frontend_dist = Path(__file__).parent.parent.parent / "frontend" / "dist"
    if frontend_dist.exists():
        app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")

    return app


app = create_app()
