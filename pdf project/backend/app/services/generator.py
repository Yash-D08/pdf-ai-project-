"""
Orchestrates generation of study materials from PDF chunks
"""
import logging
from typing import List, Dict, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

from app.services.llm_client import LLMClient
from app.services.prompts import (
    get_summary_prompt,
    get_mcq_prompt,
    get_flashcard_prompt,
    get_short_answer_prompt
)
from app.models import MCQ, Flashcard, ShortAnswerQuestion

logger = logging.getLogger(__name__)


class StudyMaterialGenerator:
    """Generates study materials from text chunks"""
    
    def __init__(self, llm_client: LLMClient, max_concurrent: int = 3):
        """
        Initialize generator
        
        Args:
            llm_client: LLM client instance
            max_concurrent: Maximum concurrent LLM calls
        """
        self.llm_client = llm_client
        self.max_concurrent = max_concurrent
    
    def generate_from_chunks(
        self,
        chunks: List[str],
        language: str = "en"
    ) -> Dict[str, Any]:
        """
        Generate study materials from text chunks
        
        Process chunks in parallel, then aggregate results
        
        Args:
            chunks: List of text chunks
            language: Language code
        
        Returns:
            Dictionary with summary, key_points, mcqs, flashcards, questions
        """
        logger.info(f"Generating study materials from {len(chunks)} chunks")
        
        # Process chunks in parallel
        chunk_results = []
        with ThreadPoolExecutor(max_workers=self.max_concurrent) as executor:
            futures = {
                executor.submit(self._process_chunk, chunk, i, language): i
                for i, chunk in enumerate(chunks)
            }
            
            for future in as_completed(futures):
                try:
                    result = future.result()
                    chunk_results.append(result)
                except Exception as e:
                    chunk_idx = futures[future]
                    logger.error(f"Error processing chunk {chunk_idx}: {e}")
        
        # Sort by chunk index
        chunk_results.sort(key=lambda x: x['chunk_index'])
        
        # Aggregate results
        all_summaries = [r['summary'] for r in chunk_results]
        all_mcqs = []
        all_flashcards = []
        all_questions = []
        
        for result in chunk_results:
            all_mcqs.extend(result.get('mcqs', []))
            all_flashcards.extend(result.get('flashcards', []))
            all_questions.extend(result.get('questions', []))
        
        # Generate final summary from chunk summaries
        combined_summary_text = "\n\n".join(all_summaries)
        final_summary = self._generate_final_summary(combined_summary_text, language)
        
        # Limit outputs to requested counts
        return {
            "summary": final_summary.get("summary", ""),
            "key_points": final_summary.get("key_points", []),
            "mcqs": all_mcqs[:12],  # Limit to 12 MCQs
            "flashcards": all_flashcards[:10],  # Limit to 10 flashcards
            "short_answer_questions": all_questions[:8]  # Limit to 8 questions
        }
    
    def _process_chunk(
        self,
        chunk: str,
        chunk_index: int,
        language: str
    ) -> Dict[str, Any]:
        """
        Process a single chunk to generate mini-summaries and materials
        
        Args:
            chunk: Text chunk
            chunk_index: Index of chunk
            language: Language code
        
        Returns:
            Dictionary with chunk results
        """
        logger.info(f"Processing chunk {chunk_index + 1}")
        
        # Generate mini-summary for this chunk
        summary_prompt = get_summary_prompt(chunk, language)
        summary_result = self.llm_client.generate_json(summary_prompt)
        
        # Generate MCQs (fewer per chunk, will aggregate)
        mcq_prompt = get_mcq_prompt(chunk, count=3, language=language)
        mcqs_data = self.llm_client.generate_json(mcq_prompt)
        mcqs = self._parse_mcqs(mcqs_data)
        
        # Generate flashcards
        flashcard_prompt = get_flashcard_prompt(chunk, count=2, language=language)
        flashcards_data = self.llm_client.generate_json(flashcard_prompt)
        flashcards = self._parse_flashcards(flashcards_data)
        
        # Generate short answer questions
        question_prompt = get_short_answer_prompt(chunk, count=2, language=language)
        questions_data = self.llm_client.generate_json(question_prompt)
        questions = self._parse_questions(questions_data)
        
        return {
            "chunk_index": chunk_index,
            "summary": summary_result.get("summary", ""),
            "key_points": summary_result.get("key_points", []),
            "mcqs": mcqs,
            "flashcards": flashcards,
            "questions": questions
        }
    
    def _generate_final_summary(
        self,
        combined_summaries: str,
        language: str
    ) -> Dict[str, Any]:
        """
        Generate final consolidated summary from chunk summaries
        
        Args:
            combined_summaries: Combined text from all chunk summaries
            language: Language code
        
        Returns:
            Dictionary with summary and key_points
        """
        prompt = get_summary_prompt(combined_summaries, language)
        return self.llm_client.generate_json(prompt)
    
    def _parse_mcqs(self, data: Any) -> List[MCQ]:
        """Parse MCQs from LLM response"""
        mcqs = []
        
        # Handle both list and dict formats
        if isinstance(data, list):
            items = data
        elif isinstance(data, dict) and "mcqs" in data:
            items = data["mcqs"]
        else:
            items = [data]
        
        for item in items:
            try:
                if isinstance(item, dict):
                    options = []
                    for opt in item.get("options", []):
                        if isinstance(opt, dict):
                            options.append({
                                "text": opt.get("text", ""),
                                "is_correct": opt.get("is_correct", False)
                            })
                        else:
                            # Handle string format
                            options.append({"text": str(opt), "is_correct": False})
                    
                    # Ensure exactly 4 options
                    while len(options) < 4:
                        options.append({"text": "Option not provided", "is_correct": False})
                    options = options[:4]
                    
                    # Ensure at least one correct answer
                    if not any(opt["is_correct"] for opt in options):
                        options[0]["is_correct"] = True
                    
                    mcqs.append(MCQ(
                        question=item.get("question", ""),
                        options=options,
                        explanation=item.get("explanation", "")
                    ))
            except Exception as e:
                logger.warning(f"Failed to parse MCQ: {e}")
                continue
        
        return mcqs
    
    def _parse_flashcards(self, data: Any) -> List[Flashcard]:
        """Parse flashcards from LLM response"""
        flashcards = []
        
        if isinstance(data, list):
            items = data
        elif isinstance(data, dict) and "flashcards" in data:
            items = data["flashcards"]
        else:
            items = [data]
        
        for item in items:
            try:
                if isinstance(item, dict):
                    flashcards.append(Flashcard(
                        front=item.get("front", ""),
                        back=item.get("back", "")
                    ))
            except Exception as e:
                logger.warning(f"Failed to parse flashcard: {e}")
                continue
        
        return flashcards
    
    def _parse_questions(self, data: Any) -> List[ShortAnswerQuestion]:
        """Parse short answer questions from LLM response"""
        questions = []
        
        if isinstance(data, list):
            items = data
        elif isinstance(data, dict) and "questions" in data:
            items = data["questions"]
        else:
            items = [data]
        
        for item in items:
            try:
                if isinstance(item, dict):
                    questions.append(ShortAnswerQuestion(
                        question=item.get("question", ""),
                        answer=item.get("answer", "")
                    ))
            except Exception as e:
                logger.warning(f"Failed to parse question: {e}")
                continue
        
        return questions

