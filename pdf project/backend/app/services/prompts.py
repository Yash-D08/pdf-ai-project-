"""
LLM prompt templates for generating study materials
"""
from typing import List


def get_summary_prompt(text: str, language: str = "en") -> str:
    """
    Generate prompt for creating a summary from text
    
    Args:
        text: The text to summarize
        language: Language code (en, hi, mr)
    
    Returns:
        Formatted prompt string
    """
    lang_map = {"en": "English", "hi": "Hindi", "mr": "Marathi"}
    lang_name = lang_map.get(language, "English")
    
    return f"""You are an expert educational content creator. Analyze the following text and create a comprehensive study summary.

Text to analyze:
{text}

Instructions:
1. Create 5-8 key bullet points that capture the most important concepts
2. Write a concise 200-300 word summary that synthesizes the main ideas
3. Use clear, academic language in {lang_name}
4. If any information is unclear or missing, explicitly state "Not enough information" rather than guessing
5. Focus on facts and concepts that are clearly stated in the text

Format your response as JSON:
{{
    "key_points": ["point 1", "point 2", ...],
    "summary": "Your 200-300 word summary here"
}}

Only return valid JSON, no additional text."""


def get_mcq_prompt(text: str, count: int = 10, language: str = "en") -> str:
    """
    Generate prompt for creating multiple choice questions
    
    Args:
        text: The text to generate questions from
        count: Number of MCQs to generate
        language: Language code
    
    Returns:
        Formatted prompt string
    """
    lang_map = {"en": "English", "hi": "Hindi", "mr": "Marathi"}
    lang_name = lang_map.get(language, "English")
    
    return f"""You are an expert exam question creator. Generate {count} high-quality multiple choice questions from the following text.

Text:
{text}

Instructions:
1. Create {count} multiple choice questions that test understanding of key concepts
2. Each question must have exactly 4 options (A, B, C, D)
3. Mark the correct answer clearly
4. Provide a 2-3 sentence explanation for why the correct answer is right
5. Questions should be exam-style and test comprehension, not just recall
6. If the text doesn't contain enough information for a question, write "Not enough information" as the explanation
7. Use {lang_name} language

Format your response as JSON array:
[
    {{
        "question": "Question text here?",
        "options": [
            {{"text": "Option A", "is_correct": true}},
            {{"text": "Option B", "is_correct": false}},
            {{"text": "Option C", "is_correct": false}},
            {{"text": "Option D", "is_correct": false}}
        ],
        "explanation": "2-3 sentence explanation here"
    }},
    ...
]

Only return valid JSON array, no additional text."""


def get_flashcard_prompt(text: str, count: int = 10, language: str = "en") -> str:
    """
    Generate prompt for creating flashcards
    
    Args:
        text: The text to generate flashcards from
        count: Number of flashcards to generate
        language: Language code
    
    Returns:
        Formatted prompt string
    """
    lang_map = {"en": "English", "hi": "Hindi", "mr": "Marathi"}
    lang_name = lang_map.get(language, "English")
    
    return f"""You are an expert flashcard creator. Generate {count} study flashcards from the following text.

Text:
{text}

Instructions:
1. Create {count} flashcards with front/back pairs
2. Front side should be a question, term, or concept
3. Back side should be a concise answer or definition
4. Keep both sides short and exam-friendly (1-2 sentences max)
5. Focus on important facts, definitions, and concepts from the text
6. If information is missing, use "Not enough information" on the back
7. Use {lang_name} language

Format your response as JSON array:
[
    {{
        "front": "Front side text",
        "back": "Back side text"
    }},
    ...
]

Only return valid JSON array, no additional text."""


def get_short_answer_prompt(text: str, count: int = 8, language: str = "en") -> str:
    """
    Generate prompt for creating short answer questions
    
    Args:
        text: The text to generate questions from
        count: Number of questions to generate
        language: Language code
    
    Returns:
        Formatted prompt string
    """
    lang_map = {"en": "English", "hi": "Hindi", "mr": "Marathi"}
    lang_name = lang_map.get(language, "English")
    
    return f"""You are an expert question creator. Generate {count} short-answer questions from the following text.

Text:
{text}

Instructions:
1. Create {count} short-answer questions that require 2-4 sentence answers
2. Questions should test understanding and application, not just recall
3. Provide a model answer for each question
4. If the text doesn't contain enough information, write "Not enough information" as the answer
5. Use {lang_name} language

Format your response as JSON array:
[
    {{
        "question": "Question text here?",
        "answer": "Model answer here (2-4 sentences)"
    }},
    ...
]

Only return valid JSON array, no additional text."""

