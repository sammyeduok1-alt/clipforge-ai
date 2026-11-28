from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.db import Base, engine

# For this starter only. Use Alembic migrations before production.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="ClipForge AI API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Tighten to your deployed origin before production.
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")

@app.get("/health")
def health():
    return {"status": "healthy", "service": "clipforge-api"}
