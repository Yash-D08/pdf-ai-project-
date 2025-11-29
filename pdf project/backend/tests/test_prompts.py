"""
Tests for prompt generation
"""
from app.services.prompts import (
    get_summary_prompt,
    get_mcq_prompt,
    get_flashcard_prompt,
    get_short_answer_prompt
)


def test_summary_prompt():
    """Test summary prompt generation"""
    text = "Sample text for testing"
    prompt = get_summary_prompt(text, "en")
    
    assert text in prompt
    assert "summary" in prompt.lower()
    assert "key points" in prompt.lower() or "bullet" in prompt.lower()


def test_mcq_prompt():
    """Test MCQ prompt generation"""
    text = "Sample text"
    prompt = get_mcq_prompt(text, count=5, language="en")
    
    assert text in prompt
    assert "5" in prompt or "five" in prompt.lower()
    assert "multiple choice" in prompt.lower()


def test_flashcard_prompt():
    """Test flashcard prompt generation"""
    text = "Sample text"
    prompt = get_flashcard_prompt(text, count=10, language="en")
    
    assert text in prompt
    assert "10" in prompt or "ten" in prompt.lower()
    assert "flashcard" in prompt.lower()


def test_short_answer_prompt():
    """Test short answer prompt generation"""
    text = "Sample text"
    prompt = get_short_answer_prompt(text, count=8, language="en")
    
    assert text in prompt
    assert "8" in prompt or "eight" in prompt.lower()
    assert "short" in prompt.lower() or "answer" in prompt.lower()

