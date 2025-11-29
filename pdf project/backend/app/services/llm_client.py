"""
Modular LLM client wrapper supporting multiple providers
"""
import os
import json
import time
import logging
from typing import Dict, Any, Optional, List
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class LLMProvider(ABC):
    """Abstract base class for LLM providers"""
    
    @abstractmethod
    def generate(self, prompt: str, max_retries: int = 3) -> str:
        """
        Generate response from LLM
        
        Args:
            prompt: The prompt to send
            max_retries: Maximum number of retry attempts
        
        Returns:
            Generated text response
        """
        pass


class OpenAIProvider(LLMProvider):
    """OpenAI API provider"""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        """
        Initialize OpenAI provider
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: Model to use (default: gpt-3.5-turbo)
        """
        try:
            import openai
            self.client = openai.OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
            self.model = model
        except ImportError:
            raise ImportError("openai package not installed. Run: pip install openai")
        except Exception as e:
            logger.warning(f"OpenAI initialization failed: {e}. Will use mock provider.")
            raise
    
    def generate(self, prompt: str, max_retries: int = 3) -> str:
        """Generate response using OpenAI API"""
        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are a helpful educational assistant."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=2000
                )
                return response.choices[0].message.content.strip()
            except Exception as e:
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 2  # Exponential backoff
                    logger.warning(f"OpenAI API error (attempt {attempt + 1}/{max_retries}): {e}. Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"OpenAI API failed after {max_retries} attempts: {e}")
                    raise


class MockProvider(LLMProvider):
    """Mock LLM provider for offline/demo use"""
    
    def generate(self, prompt: str, max_retries: int = 3) -> str:
        """
        Generate mock structured responses based on prompt type
        
        This allows the frontend to work even without an LLM API key
        """
        # Simulate API delay
        time.sleep(0.5)
        
        # Detect prompt type and return appropriate mock response
        if "key_points" in prompt.lower() or "summary" in prompt.lower():
            return json.dumps({
                "key_points": [
                    "Key concept 1 from the document",
                    "Important principle 2",
                    "Main idea 3",
                    "Critical point 4",
                    "Essential detail 5"
                ],
                "summary": "This is a mock summary of the document content. It provides an overview of the main topics and concepts discussed. The document covers important information that would be useful for study purposes. This summary is generated for demonstration purposes when no LLM API key is configured."
            })
        
        elif "multiple choice" in prompt.lower() or "mcq" in prompt.lower():
            return json.dumps([
                {
                    "question": "What is the main topic discussed in this document?",
                    "options": [
                        {"text": "Option A: Primary topic", "is_correct": True},
                        {"text": "Option B: Secondary topic", "is_correct": False},
                        {"text": "Option C: Unrelated topic", "is_correct": False},
                        {"text": "Option D: Minor detail", "is_correct": False}
                    ],
                    "explanation": "The document primarily focuses on the main topic as outlined in the introduction and conclusion sections."
                },
                {
                    "question": "Which statement best describes the key concept?",
                    "options": [
                        {"text": "Option A: Incorrect description", "is_correct": False},
                        {"text": "Option B: Correct description", "is_correct": True},
                        {"text": "Option C: Partial description", "is_correct": False},
                        {"text": "Option D: Misleading description", "is_correct": False}
                    ],
                    "explanation": "The key concept is accurately described in option B, as supported by the evidence in the document."
                }
            ])
        
        elif "flashcard" in prompt.lower():
            return json.dumps([
                {"front": "What is the definition of key term?", "back": "The definition is the explanation of the key term as described in the document."},
                {"front": "What are the main components?", "back": "The main components include component 1, component 2, and component 3."}
            ])
        
        elif "short-answer" in prompt.lower() or "short answer" in prompt.lower():
            return json.dumps([
                {
                    "question": "Explain the main concept in your own words.",
                    "answer": "The main concept refers to the central idea discussed throughout the document. It encompasses several related sub-concepts and provides a framework for understanding the topic."
                },
                {
                    "question": "What are the key implications?",
                    "answer": "The key implications include practical applications, theoretical significance, and potential future developments in the field."
                }
            ])
        
        # Default fallback
        return json.dumps({"response": "Mock response generated for demonstration purposes."})


class LLMClient:
    """
    Modular LLM client that can switch between providers
    """
    
    def __init__(self, provider: Optional[str] = None, api_key: Optional[str] = None):
        """
        Initialize LLM client
        
        Args:
            provider: Provider name ("openai", "mock", or None for auto-detect)
            api_key: API key for the provider
        """
        self.provider_name = provider or os.getenv("LLM_PROVIDER", "auto")
        self.api_key = api_key
        
        # Initialize provider
        if self.provider_name == "openai" or (self.provider_name == "auto" and os.getenv("OPENAI_API_KEY")):
            try:
                self.provider = OpenAIProvider(api_key=self.api_key)
                logger.info("Using OpenAI provider")
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI, falling back to mock: {e}")
                self.provider = MockProvider()
        else:
            logger.info("Using Mock provider (no API key configured)")
            self.provider = MockProvider()
    
    def generate(self, prompt: str, max_retries: int = 3) -> str:
        """
        Generate response from configured LLM provider
        
        Args:
            prompt: The prompt to send
            max_retries: Maximum retry attempts
        
        Returns:
            Generated text response
        """
        return self.provider.generate(prompt, max_retries)
    
    def generate_json(self, prompt: str, max_retries: int = 3) -> Dict[str, Any]:
        """
        Generate JSON response and parse it
        
        Args:
            prompt: The prompt to send
            max_retries: Maximum retry attempts
        
        Returns:
            Parsed JSON as dictionary
        """
        response = self.generate(prompt, max_retries)
        
        # Try to extract JSON from response (in case LLM adds extra text)
        try:
            # Find JSON in response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            if start_idx == -1:
                # Try array format
                start_idx = response.find('[')
                end_idx = response.rfind(']') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
            else:
                return json.loads(response)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}\nResponse: {response[:200]}")
            raise ValueError(f"LLM returned invalid JSON: {e}")

