import json
import os
import subprocess
from pathlib import Path
from sqlalchemy.orm import Session
from app.db import SessionLocal
from app.models import VideoJob
from app.config import settings
from app.storage import upload_file
from openai import OpenAI

def _run(cmd: list[str]):
    subprocess.run(cmd, check=True, capture_output=True, text=True)

def process_video_job(job_id: str, source_path: str):
    db: Session = SessionLocal()
    workdir = Path("/tmp") / f"clipforge-{job_id}"
    workdir.mkdir(parents=True, exist_ok=True)
    try:
        job = db.get(VideoJob, job_id)
        if not job:
            return
        job.status, job.current_stage, job.progress = "processing", "extracting_audio", 10
        db.commit()

        audio_path = workdir / "audio.mp3"
        _run(["ffmpeg", "-y", "-i", source_path, "-vn", "-ac", "1",
              "-ar", "16000", "-b:a", "64k", str(audio_path)])

        transcript_text = ""
        if settings.openai_api_key:
            job.current_stage, job.progress = "transcribing", 35
            db.commit()
            client = OpenAI(api_key=settings.openai_api_key)
            # Whisper file uploads have a size limit. This starter rejects oversized audio
            # rather than silently sending a request that will fail.
            if audio_path.stat().st_size > 24 * 1024 * 1024:
                raise ValueError("Extracted audio exceeds 24MB. Add chunked transcription before processing longer videos.")
            with audio_path.open("rb") as audio:
                result = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio,
                    response_format="text",
                )
            transcript_text = str(result)
        else:
            transcript_text = "OPENAI_API_KEY is not configured; transcription was skipped."

        job.current_stage, job.progress = "saving_results", 85
        db.commit()

        result = {"transcript": transcript_text, "clips": [],
                  "note": "This starter does not yet generate highlight clips, face tracking, or burned captions."}
        job.result_json = json.dumps(result)
        job.status, job.current_stage, job.progress = "completed", "completed", 100
        db.commit()
    except Exception as exc:
        db.rollback()
        job = db.get(VideoJob, job_id)
        if job:
            job.status = "failed"
            job.current_stage = "failed"
            job.error_message = str(exc)[:2000]
            db.commit()
    finally:
        db.close()
