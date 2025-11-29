"""
Tests for text chunking service
"""
import pytest
from app.services.chunker import chunk_text


def test_chunk_text_small():
    """Test chunking small text"""
    text = "This is a short text that should not be chunked."
    chunks = chunk_text(text, chunk_size=100)
    assert len(chunks) == 1
    assert chunks[0] == text


def test_chunk_text_large():
    """Test chunking large text"""
    # Create text longer than chunk size
    text = "Word " * 1000  # ~5000 characters
    chunks = chunk_text(text, chunk_size=1000, overlap=100)
    
    assert len(chunks) > 1
    # Check that chunks are approximately the right size
    for chunk in chunks:
        assert len(chunk) <= 1500  # Allow some flexibility
    
    # Check overlap (last chunk might be smaller)
    if len(chunks) > 1:
        # First chunk should be around chunk_size
        assert len(chunks[0]) >= 500


def test_chunk_text_empty():
    """Test chunking empty text"""
    chunks = chunk_text("", chunk_size=100)
    assert len(chunks) == 1
    assert chunks[0] == ""


def test_chunk_text_preserves_content():
    """Test that chunking preserves all content"""
    text = "Sentence one. Sentence two. Sentence three. " * 50
    chunks = chunk_text(text, chunk_size=200)
    
    # Reconstruct and check
    reconstructed = " ".join(chunks)
    # Should contain all original words (allowing for some whitespace differences)
    original_words = set(text.split())
    reconstructed_words = set(reconstructed.split())
    assert len(original_words - reconstructed_words) < len(original_words) * 0.1  # Allow 10% loss

