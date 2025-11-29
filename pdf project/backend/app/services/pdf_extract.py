"""
PDF text extraction service using pdfplumber
"""
import logging
import re
from typing import Optional
import pdfplumber

logger = logging.getLogger(__name__)


def extract_text_from_pdf(pdf_path: str, remove_headers_footers: bool = True) -> str:
    """
    Extract text from PDF file
    
    Args:
        pdf_path: Path to PDF file
        remove_headers_footers: Whether to attempt header/footer removal
    
    Returns:
        Extracted text as string
    """
    try:
        text_parts = []
        
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                page_text = page.extract_text()
                if page_text:
                    if remove_headers_footers:
                        page_text = clean_headers_footers(page_text, page_num)
                    text_parts.append(page_text)
        
        full_text = "\n\n".join(text_parts)
        
        # Additional cleaning: remove excessive whitespace
        full_text = re.sub(r'\n{3,}', '\n\n', full_text)  # Max 2 newlines
        full_text = re.sub(r' {2,}', ' ', full_text)  # Max 1 space
        
        logger.info(f"Extracted {len(full_text)} characters from PDF")
        return full_text.strip()
    
    except Exception as e:
        logger.error(f"Error extracting text from PDF: {e}")
        raise ValueError(f"Failed to extract text from PDF: {e}")


def clean_headers_footers(text: str, page_num: int) -> str:
    """
    Attempt to remove headers and footers from page text
    
    This is a simple heuristic-based approach. For production,
    consider using more sophisticated methods.
    
    Args:
        text: Page text
        page_num: Page number
    
    Returns:
        Cleaned text
    """
    lines = text.split('\n')
    
    if len(lines) < 3:
        return text
    
    # Common patterns for headers/footers:
    # - First/last 1-2 lines are often headers/footers
    # - Lines with page numbers
    # - Very short lines at start/end
    # - Repeated text across pages
    
    cleaned_lines = []
    
    for i, line in enumerate(lines):
        line_stripped = line.strip()
        
        # Skip very short lines at start/end (likely headers/footers)
        if (i < 2 or i >= len(lines) - 2) and len(line_stripped) < 20:
            # Check if it looks like a page number or header
            if re.match(r'^\d+$', line_stripped) or len(line_stripped) < 10:
                continue
        
        # Skip lines that are just page numbers
        if re.match(r'^Page \d+$|^\d+$|^Page \d+ of \d+$', line_stripped, re.IGNORECASE):
            continue
        
        cleaned_lines.append(line)
    
    return '\n'.join(cleaned_lines)

