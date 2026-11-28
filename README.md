# ClipForge AI — Replit starter

This is a **starter project**, not a recovered copy of every code fragment from earlier chats and not yet a complete production video editor.

It provides:
- Next.js frontend
- FastAPI backend
- Replit run/build configuration
- FFmpeg dependency declaration
- PostgreSQL-compatible SQLAlchemy setup (SQLite fallback for local smoke tests)
- Video upload endpoint
- Background processing scaffold
- R2 storage adapter
- OpenAI transcription/highlight integration scaffold

## Important limitations
1. The first processing pipeline is intentionally conservative. It extracts audio, transcribes it when `OPENAI_API_KEY` is configured, and saves job status. It does not yet implement the complete face tracking, polished 9:16 reframing, animated captions, or production-grade clip pipeline from the earlier design.
2. BackgroundTasks are not durable. A Replit restart can interrupt a job. Add durable queue/recovery before accepting paying customers.
3. Authentication, Clerk JWT verification, credits, Paystack and Stripe are not activated in this starter. Do not take payments until these are implemented and tested.
4. The upload endpoint currently accepts a multipart upload through FastAPI. For very large videos, switch to direct multipart uploads to R2.
5. Use Replit PostgreSQL by setting `DATABASE_URL` in Secrets. Never commit secrets.

## Replit setup
1. Import this repository into Replit.
2. Add `DATABASE_URL` in Replit Secrets. Replit PostgreSQL supplies this value.
3. Add `OPENAI_API_KEY` if you want transcription.
4. Optionally add the five `R2_*` secrets to use Cloudflare R2. Without them, uploaded files are stored in the app's temporary `uploads/` directory for testing.
5. Run `bash build.sh`, then press Run.
6. Open Preview. The UI is served on port 3000; FastAPI is on port 8000.
7. Test the API health route at `/api/health` through the frontend rewrite.

## Environment variables
See `.env.example`. Put real values in Replit Secrets, not in this file.

## GitHub
Upload the contents of this folder into the root of a private GitHub repository named `clipforge-ai`. Do not upload `.env` files or secrets.
