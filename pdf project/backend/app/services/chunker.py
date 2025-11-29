"""
Text chunking service for splitting large documents
"""
import logging
from typing import List

logger = logging.getLogger(__name__)


def chunk_text(text: str, chunk_size: int = 3000, overlap: int = 200) -> List[str]:
    """
    Split text into chunks of approximately chunk_size characters
    
    Args:
        text: Text to chunk
        chunk_size: Target size for each chunk (characters)
        overlap: Number of characters to overlap between chunks
    
    Returns:
        List of text chunks
    """
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        # Calculate end position
        end = start + chunk_size
        
        if end >= len(text):
            # Last chunk
            chunks.append(text[start:])
            break
        
        # Try to break at sentence boundary (prefer . ! ? followed by space)
        # Look for sentence endings near the end of chunk
        search_start = max(start, end - 500)  # Search in last 500 chars
        sentence_end = -1
        
        for i in range(end - 1, search_start, -1):
            if text[i] in '.!?' and i + 1 < len(text):
                if text[i + 1] in ' \n':
                    sentence_end = i + 1
                    break
        
        # If no sentence boundary found, try paragraph boundary
        if sentence_end == -1:
            for i in range(end - 1, search_start, -1):
                if text[i] == '\n' and i > 0 and text[i-1] == '\n':
                    sentence_end = i
                    break
        
        # If still no good break point, just break at chunk_size
        if sentence_end == -1:
            sentence_end = end
        
        # Extract chunk
        chunk = text[start:sentence_end].strip()
        if chunk:
            chunks.append(chunk)
        
        # Move start position with overlap
        start = max(start + 1, sentence_end - overlap)
    
    logger.info(f"Split text into {len(chunks)} chunks (target size: {chunk_size} chars)")
    return chunks

