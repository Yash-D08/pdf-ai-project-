"""
Background job worker using RQ (Redis Queue)
"""
import os
import logging
import json
from pathlib import Path
from typing import Dict, Any
from redis import Redis
from rq import Queue, Worker
from rq.job import Job

from app.services.pdf_extract import extract_text_from_pdf
from app.services.chunker import chunk_text
from app.services.llm_client import LLMClient
from app.services.generator import StudyMaterialGenerator
from app.services.tts import generate_audio
from app.models import JobStatus

logger = logging.getLogger(__name__)

# Initialize Redis connection
redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
redis_conn = Redis.from_url(redis_url)

# Initialize queue
job_queue = Queue("pdf_processing", connection=redis_conn)

# Storage path for files
STORAGE_PATH = Path(os.getenv("STORAGE_PATH", "./storage"))
STORAGE_PATH.mkdir(parents=True, exist_ok=True)
(STORAGE_PATH / "uploads").mkdir(exist_ok=True)
(STORAGE_PATH / "results").mkdir(exist_ok=True)
(STORAGE_PATH / "audio").mkdir(exist_ok=True)


def process_pdf_job(job_id: str, pdf_path: str, language: str = "en") -> Dict[str, Any]:
    """
    Process PDF job: extract, chunk, generate materials, create audio
    
    This function runs in the background worker
    
    Args:
        job_id: Unique job identifier
        pdf_path: Path to uploaded PDF file
        language: Language code
    
    Returns:
        Dictionary with all generated materials
    """
    result_path = STORAGE_PATH / "results" / f"{job_id}.json"
    
    try:
        # Update status: extracting
        _update_job_status(job_id, JobStatus.EXTRACTING, progress=10)
        
        # Extract text from PDF
        logger.info(f"[Job {job_id}] Extracting text from PDF...")
        text = extract_text_from_pdf(pdf_path)
        
        if not text or len(text.strip()) < 100:
            raise ValueError("Extracted text is too short or empty")
        
        # Update status: chunking
        _update_job_status(job_id, JobStatus.CHUNKING, progress=30)
        
        # Chunk text
        logger.info(f"[Job {job_id}] Chunking text...")
        chunks = chunk_text(text, chunk_size=3000, overlap=200)
        
        # Update status: generating
        _update_job_status(job_id, JobStatus.GENERATING, progress=50)
        
        # Initialize LLM client and generator
        llm_client = LLMClient()
        generator = StudyMaterialGenerator(llm_client, max_concurrent=3)
        
        # Generate study materials
        logger.info(f"[Job {job_id}] Generating study materials...")
        results = generator.generate_from_chunks(chunks, language=language)
        
        # Generate audio
        logger.info(f"[Job {job_id}] Generating audio...")
        audio_path = STORAGE_PATH / "audio" / f"{job_id}.mp3"
        try:
            summary_text = results.get("summary", "")
            if summary_text:
                generate_audio(summary_text, str(audio_path), language)
                results["audio_path"] = str(audio_path)
        except Exception as e:
            logger.warning(f"[Job {job_id}] Audio generation failed: {e}")
            results["audio_path"] = None
        
        # Save results
        results["job_id"] = job_id
        results["status"] = JobStatus.DONE.value
        with open(result_path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        # Update status: done
        _update_job_status(job_id, JobStatus.DONE, progress=100)
        
        logger.info(f"[Job {job_id}] Processing complete")
        return results
    
    except Exception as e:
        logger.error(f"[Job {job_id}] Error processing job: {e}", exc_info=True)
        
        # Save error result
        error_result = {
            "job_id": job_id,
            "status": JobStatus.ERROR.value,
            "error": str(e)
        }
        with open(result_path, "w", encoding="utf-8") as f:
            json.dump(error_result, f, indent=2)
        
        # Update status: error
        _update_job_status(job_id, JobStatus.ERROR, error=str(e))
        
        raise


def _update_job_status(
    job_id: str,
    status: JobStatus,
    progress: float = None,
    error: str = None
):
    """
    Update job status in Redis
    
    Args:
        job_id: Job identifier
        status: New status
        progress: Progress percentage (0-100)
        error: Error message if any
    """
    status_data = {
        "status": status.value,
        "progress": progress
    }
    if error:
        status_data["error"] = error
    
    redis_conn.setex(
        f"job_status:{job_id}",
        86400,  # 24 hours TTL
        json.dumps(status_data)
    )


def get_job_status(job_id: str) -> Dict[str, Any]:
    """
    Get current job status from Redis
    
    Args:
        job_id: Job identifier
    
    Returns:
        Status dictionary
    """
    status_json = redis_conn.get(f"job_status:{job_id}")
    if status_json:
        return json.loads(status_json)
    
    # Check if job exists in RQ
    try:
        job = Job.fetch(job_id, connection=redis_conn)
        if job.is_finished:
            return {"status": JobStatus.DONE.value, "progress": 100}
        elif job.is_failed:
            return {"status": JobStatus.ERROR.value, "error": str(job.exc_info)}
        elif job.is_started:
            return {"status": JobStatus.GENERATING.value, "progress": 50}
        else:
            return {"status": JobStatus.QUEUED.value, "progress": 0}
    except Exception:
        return {"status": JobStatus.QUEUED.value, "progress": 0}

