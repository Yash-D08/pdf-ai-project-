"""
Tests for PDF extraction service
"""
import pytest
import tempfile
from pathlib import Path
from app.services.pdf_extract import extract_text_from_pdf


def test_extract_text_from_pdf():
    """Test PDF text extraction"""
    # Create a simple test PDF (this is a mock test)
    # In a real scenario, you would use a sample PDF file
    
    # For now, test that the function handles errors correctly
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
        tmp_path = tmp.name
        # Write minimal PDF content (this won't be valid, but tests error handling)
        tmp.write(b'%PDF-1.4\n')
    
    try:
        # Should raise an error for invalid PDF
        with pytest.raises((ValueError, Exception)):
            extract_text_from_pdf(tmp_path)
    finally:
        Path(tmp_path).unlink(missing_ok=True)


def test_extract_text_handles_missing_file():
    """Test that extraction handles missing files"""
    with pytest.raises((ValueError, FileNotFoundError)):
        extract_text_from_pdf("nonexistent_file.pdf")

