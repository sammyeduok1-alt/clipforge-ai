import os
import uuid
from pathlib import Path
from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import VideoJob
from app.config import settings
from app.processor import process_video_job
from app.storage import upload_file, r2_enabled

router = APIRouter()
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@router.get("/health")
def api_health():
    return {"status": "healthy"}

@router.post("/upload")
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".mp4", ".mov", ".m4v"}:
        raise HTTPException(400, "Upload an MP4 or MOV video.")
    job_id = str(uuid.uuid4())
    local_path = UPLOAD_DIR / f"{job_id}{suffix}"
    size = 0
    try:
        with local_path.open("wb") as out:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > settings.max_upload_size:
                    raise HTTPException(413, "Video exceeds the configured upload limit.")
                out.write(chunk)
        key = f"originals/{job_id}/{file.filename}"
        if r2_enabled():
            upload_file(str(local_path), key)
        job = VideoJob(id=job_id, filename=file.filename or "video",
                       storage_key=key if r2_enabled() else str(local_path),
                       status="queued", progress=0, current_stage="queued")
        db.add(job)
        db.commit()
        background_tasks.add_task(process_video_job, job_id, str(local_path))
        return {"job_id": job_id, "status": "queued"}
    except Exception:
        if local_path.exists():
            local_path.unlink(missing_ok=True)
        raise

@router.get("/jobs/{job_id}")
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.get(VideoJob, job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    return {
        "job_id": job.id,
        "status": job.status,
        "progress": job.progress,
        "current_stage": job.current_stage,
        "error_message": job.error_message,
        "result": job.result_json,
    }
