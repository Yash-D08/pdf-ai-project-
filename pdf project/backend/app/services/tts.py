"""
Text-to-Speech service with support for multiple providers
"""
import os
import logging
from typing import Optional
from pathlib import Path

logger = logging.getLogger(__name__)


def generate_audio(text: str, output_path: str, language: str = "en") -> str:
    """
    Generate audio file from text using available TTS provider
    
    Args:
        text: Text to convert to speech
        output_path: Path to save audio file
        language: Language code (en, hi, mr)
    
    Returns:
        Path to generated audio file
    """
    # Try ElevenLabs first if API key is available
    elevenlabs_key = os.getenv("ELEVENLABS_API_KEY")
    if elevenlabs_key:
        try:
            return _generate_with_elevenlabs(text, output_path, language, elevenlabs_key)
        except Exception as e:
            logger.warning(f"ElevenLabs TTS failed: {e}. Falling back to gTTS.")
    
    # Fallback to gTTS
    return _generate_with_gtts(text, output_path, language)


def _generate_with_elevenlabs(
    text: str,
    output_path: str,
    language: str,
    api_key: str
) -> str:
    """
    Generate audio using ElevenLabs API
    
    Args:
        text: Text to convert
        output_path: Output file path
        language: Language code
        api_key: ElevenLabs API key
    
    Returns:
        Path to audio file
    """
    try:
        from elevenlabs import generate, save, set_api_key
        
        set_api_key(api_key)
        
        # Map language codes to ElevenLabs voice IDs (using default voices)
        # For production, you might want to configure specific voice IDs
        voice_id = "21m00Tcm4TlvDq8ikWAM"  # Default voice
        
        # Generate audio
        audio = generate(
            text=text,
            voice=voice_id,
            model="eleven_monolingual_v1"
        )
        
        # Save to file
        save(audio, output_path)
        logger.info(f"Generated audio with ElevenLabs: {output_path}")
        return output_path
    
    except ImportError:
        raise ImportError("elevenlabs package not installed. Run: pip install elevenlabs")
    except Exception as e:
        raise Exception(f"ElevenLabs TTS error: {e}")


def _generate_with_gtts(text: str, output_path: str, language: str) -> str:
    """
    Generate audio using Google Text-to-Speech (gTTS)
    
    Args:
        text: Text to convert
        output_path: Output file path
        language: Language code (en, hi, mr)
    
    Returns:
        Path to audio file
    """
    try:
        from gtts import gTTS
        import io
        
        # Map language codes
        lang_map = {
            "en": "en",
            "hi": "hi",
            "mr": "mr"
        }
        tts_lang = lang_map.get(language, "en")
        
        # Create gTTS object
        tts = gTTS(text=text, lang=tts_lang, slow=False)
        
        # Save to file
        tts.save(output_path)
        logger.info(f"Generated audio with gTTS: {output_path}")
        return output_path
    
    except ImportError:
        raise ImportError("gtts package not installed. Run: pip install gtts")
    except Exception as e:
        raise Exception(f"gTTS error: {e}")

