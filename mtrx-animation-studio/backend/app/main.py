"""
MTRX Animation Studio - FastAPI Main Application
"""

from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.config import settings
from app.routers import stories, characters, episodes, batches, jobs, spikes, publishing

app = FastAPI(
    title="MTRX Animation Studio API",
    description="Local-first AI-powered animated storytelling and publishing platform",
    version="1.0.0"
)

# CORS Middleware (Bound strictly to localhost frontends)
origins = [origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routers
app.include_router(stories.router)
app.include_router(characters.router)
app.include_router(episodes.router)
app.include_router(batches.router)
app.include_router(jobs.router)
app.include_router(spikes.router)
app.include_router(publishing.router)

# Mount Static Storage Files
storage_path = Path(settings.STORAGE_PATH)
storage_path.mkdir(parents=True, exist_ok=True)
app.mount("/storage", StaticFiles(directory=str(storage_path)), name="storage")

@app.get("/api/health")
def healthcheck():
    return {
        "status": "healthy",
        "studio": "MTRX Animation Studio",
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "database": "SQLite WAL"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
