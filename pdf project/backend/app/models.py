"""
Pydantic models for request/response validation
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class JobStatus(str, Enum):
    """Job processing status"""
    QUEUED = "queued"
    EXTRACTING = "extracting"
    CHUNKING = "chunking"
    GENERATING = "generating"
    DONE = "done"
    ERROR = "error"


class UploadResponse(BaseModel):
    """Response after PDF upload"""
    job_id: str = Field(..., description="Unique job identifier")
    status: JobStatus = Field(..., description="Current job status")
    message: str = Field(..., description="Status message")


class MCQOption(BaseModel):
    """Single MCQ option"""
    text: str = Field(..., description="Option text")
    is_correct: bool = Field(..., description="Whether this option is correct")


class MCQ(BaseModel):
    """Multiple choice question"""
    question: str = Field(..., description="Question text")
    options: List[MCQOption] = Field(..., description="List of 4 options")
    explanation: str = Field(..., description="Explanation for the correct answer")


class Flashcard(BaseModel):
    """Flashcard front/back pair"""
    front: str = Field(..., description="Front side of flashcard")
    back: str = Field(..., description="Back side of flashcard")


class ShortAnswerQuestion(BaseModel):
    """Short answer question"""
    question: str = Field(..., description="Question text")
    answer: str = Field(..., description="Expected answer")


class JobResult(BaseModel):
    """Complete job results"""
    job_id: str = Field(..., description="Job identifier")
    status: JobStatus = Field(..., description="Current status")
    summary: Optional[str] = Field(None, description="Generated summary")
    key_points: Optional[List[str]] = Field(None, description="Key bullet points")
    mcqs: Optional[List[MCQ]] = Field(None, description="Multiple choice questions")
    flashcards: Optional[List[Flashcard]] = Field(None, description="Flashcards")
    short_answer_questions: Optional[List[ShortAnswerQuestion]] = Field(
        None, description="Short answer questions"
    )
    error: Optional[str] = Field(None, description="Error message if status is error")
    progress: Optional[float] = Field(None, description="Progress percentage (0-100)")


class GenerateRequest(BaseModel):
    """Direct generation request (synchronous)"""
    pdf_url: Optional[str] = Field(None, description="URL to PDF file")
    language: str = Field("en", description="Language code (en, hi, mr)")


class ChunkResult(BaseModel):
    """Result from processing a single chunk"""
    chunk_index: int
    summary: str
    mcqs: List[MCQ]
    flashcards: List[Flashcard]
    questions: List[ShortAnswerQuestion]

