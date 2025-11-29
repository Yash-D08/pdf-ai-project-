"""
Tests for LLM client
"""
import pytest
from app.services.llm_client import LLMClient, MockProvider


def test_mock_provider():
    """Test mock provider generates responses"""
    provider = MockProvider()
    
    # Test summary prompt
    prompt = "Create a summary"
    response = provider.generate(prompt)
    assert response is not None
    assert len(response) > 0


def test_llm_client_mock():
    """Test LLM client with mock provider"""
    client = LLMClient(provider="mock")
    
    prompt = '{"key_points": ["test"], "summary": "test summary"}'
    response = client.generate(prompt)
    assert response is not None


def test_llm_client_json_parsing():
    """Test JSON parsing in LLM client"""
    client = LLMClient(provider="mock")
    
    # Test that generate_json returns valid dict
    prompt = "Generate summary"
    result = client.generate_json(prompt)
    assert isinstance(result, dict)
    assert "key_points" in result or "summary" in result or "response" in result

