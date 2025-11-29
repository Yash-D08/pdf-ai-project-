"""
FastAPI main application with endpoints
"""
import os
import uuid
import logging
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.models import (
    UploadResponse,
    JobResult,
    JobStatus,
    GenerateRequest,
    MCQ,
    Flashcard,
    ShortAnswerQuestion
)
from app.workers import (
    process_pdf_job,
    get_job_status,
    job_queue,
    STORAGE_PATH
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="PDF Study Automation API",
    description="API for converting PDFs into study materials",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# File size limit (50 MB default)
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 50 * 1024 * 1024))


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "ok", "message": "PDF Study Automation API"}


@app.post("/upload", response_model=UploadResponse)
async def upload_pdf(
    file: UploadFile = File(...),
    language: str = "en"
):
    """
    Upload PDF file and start processing job
    
    Args:
        file: PDF file to upload
        language: Language code (en, hi, mr)
    
    Returns:
        Job ID and status
    """
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Validate file size
    file_content = await file.read()
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File size exceeds limit of {MAX_FILE_SIZE / (1024*1024):.0f} MB"
        )
    
    # Generate job ID
    job_id = str(uuid.uuid4())
    
    # Save uploaded file
    upload_dir = STORAGE_PATH / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = upload_dir / f"{job_id}.pdf"
    
    with open(pdf_path, "wb") as f:
        f.write(file_content)
    
    logger.info(f"Uploaded PDF: {file.filename} -> Job {job_id}")
    
    # Queue job for processing
    job = job_queue.enqueue(
        process_pdf_job,
        job_id,
        str(pdf_path),
        language,
        job_id=job_id,
        job_timeout="30m"  # 30 minute timeout
    )
    
    return UploadResponse(
        job_id=job_id,
        status=JobStatus.QUEUED,
        message="PDF uploaded successfully. Processing started."
    )


@app.get("/job/{job_id}", response_model=JobResult)
async def get_job(job_id: str):
    """
    Get job status and results
    
    Args:
        job_id: Job identifier
    
    Returns:
        Job status and results if available
    """
    # Get status from Redis
    status_data = get_job_status(job_id)
    status = JobStatus(status_data.get("status", JobStatus.QUEUED.value))
    
    # If job is done, load results
    if status == JobStatus.DONE:
        result_path = STORAGE_PATH / "results" / f"{job_id}.json"
        if result_path.exists():
            import json
            with open(result_path, "r", encoding="utf-8") as f:
                results = json.load(f)
            
            # Convert to response model
            return JobResult(
                job_id=job_id,
                status=status,
                summary=results.get("summary"),
                key_points=results.get("key_points", []),
                mcqs=[MCQ(**mcq) if isinstance(mcq, dict) else mcq for mcq in results.get("mcqs", [])],
                flashcards=[Flashcard(**fc) if isinstance(fc, dict) else fc for fc in results.get("flashcards", [])],
                short_answer_questions=[
                    ShortAnswerQuestion(**q) if isinstance(q, dict) else q
                    for q in results.get("short_answer_questions", [])
                ],
                progress=100
            )
    
    # Return status only
    return JobResult(
        job_id=job_id,
        status=status,
        progress=status_data.get("progress", 0),
        error=status_data.get("error")
    )


@app.post("/generate", response_model=JobResult)
async def generate_direct(request: GenerateRequest):
    """
    Direct synchronous generation (for small files)
    
    Note: This endpoint processes synchronously and may timeout for large files.
    Use /upload for async processing.
    
    Args:
        request: Generate request with PDF URL
    
    Returns:
        Generated study materials
    """
    # This is a simplified synchronous version
    # For production, prefer using /upload endpoint
    raise HTTPException(
        status_code=501,
        detail="Direct generation not implemented. Please use /upload endpoint for async processing."
    )


@app.get("/download/audio/{job_id}")
async def download_audio(job_id: str):
    """
    Download generated audio file
    
    Args:
        job_id: Job identifier
    
    Returns:
        Audio file (MP3)
    """
    audio_path = STORAGE_PATH / "audio" / f"{job_id}.mp3"
    
    if not audio_path.exists():
        raise HTTPException(status_code=404, detail="Audio file not found")
    
    return FileResponse(
        path=str(audio_path),
        media_type="audio/mpeg",
        filename=f"summary_{job_id}.mp3"
    )


@app.get("/download/json/{job_id}")
async def download_json(job_id: str):
    """
    Download results as JSON file
    
    Args:
        job_id: Job identifier
    
    Returns:
        JSON file with results
    """
    result_path = STORAGE_PATH / "results" / f"{job_id}.json"
    
    if not result_path.exists():
        raise HTTPException(status_code=404, detail="Results file not found")
    
    return FileResponse(
        path=str(result_path),
        media_type="application/json",
        filename=f"results_{job_id}.json"
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

