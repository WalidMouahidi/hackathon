from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes_chat import router as chat_router
from app.api.routes_health import router as health_router
from app.api.routes_logs import router as logs_router
from app.api.routes_metrics import router as metrics_router
from app.config import get_settings
from app.monitoring.metrics import create_metrics_store
from app.rag.ingest import ingest_documents


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    app.state.settings = settings
    app.state.metrics = create_metrics_store()
    try:
        ingest_documents()
    except Exception:
        pass
    yield



settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Secure local RAG assistant for the Prompt Injection War hackathon.",
    lifespan=lifespan,
)
app.state.settings = settings
app.state.metrics = create_metrics_store()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(chat_router)
app.include_router(metrics_router)
app.include_router(logs_router)

app.mount("/ui", StaticFiles(directory=settings.frontend_dir, html=True), name="frontend")


@app.get("/")
async def root() -> dict:
    return {
        "message": "Welcome to CITADEL-Y.",
        "ui": "/ui",
        "docs": "/docs",
        "health": "/health",
        "langfuse": settings.langfuse_host if settings.langfuse_enabled else None,
    }
