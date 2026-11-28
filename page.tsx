"use client";

import { useState } from "react";

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [jobId, setJobId] = useState("");
  const [status, setStatus] = useState("");
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState("");

  async function upload() {
    if (!file) return;
    setError("");
    setStatus("Uploading...");
    const body = new FormData();
    body.append("file", file);
    try {
      const response = await fetch("/api/upload", { method: "POST", body });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Upload failed");
      setJobId(data.job_id);
      setStatus("Queued");
      poll(data.job_id);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong");
      setStatus("");
    }
  }

  async function poll(id: string) {
    const timer = setInterval(async () => {
      try {
        const response = await fetch(`/api/jobs/${id}`, { cache: "no-store" });
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Could not check job");
        setStatus(data.current_stage || data.status);
        setProgress(data.progress || 0);
        if (data.status === "completed" || data.status === "failed") {
          clearInterval(timer);
          if (data.error_message) setError(data.error_message);
        }
      } catch (e) {
        clearInterval(timer);
        setError(e instanceof Error ? e.message : "Status check failed");
      }
    }, 3000);
  }

  return (
    <main>
      <h1>ClipForge AI</h1>
      <p className="muted">Upload a video you own and start processing it.</p>
      <section className="card">
        <h2>Upload your video</h2>
        <input type="file" accept="video/mp4,video/quicktime,.mp4,.mov" onChange={(e) => setFile(e.target.files?.[0] || null)} />
        <button onClick={upload} disabled={!file}>Upload and process</button>
        {status && <p>Status: {status} — {progress}%</p>}
        {jobId && <p className="muted">Job ID: {jobId}</p>}
        {error && <p role="alert">{error}</p>}
      </section>
      <section className="card">
        <h3>Starter version notice</h3>
        <p className="muted">This starter verifies upload, background processing, job tracking and optional transcription. Highlight selection, vertical clip rendering, animated captions, authentication and payments still need to be integrated and tested before launch.</p>
      </section>
    </main>
  );
}
