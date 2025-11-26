"""
ElevenLabs Text-to-Speech Generation Module

This module provides functionality to generate audio from text using the ElevenLabs API.
It includes optional audio cutting functionality for multi-avatar videos.

For PROMME: This is a simplified extraction from the teleCreaaiQdrant project.
You can use this as-is or simplify further if you don't need audio cutting.
"""

import os
import time
import logging
import base64
import requests
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Загружаем .env файл (если есть)
env_path = Path(__file__).parent.parent / "config" / ".env"
if env_path.exists():
    load_dotenv(env_path)

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ElevenLabs API Configuration (load from environment variables)
ELEVENLABS_API_KEY = os.environ.get("ELEVENLABS_API_KEY")
ELEVENLABS_VOICE_ID = os.environ.get("ELEVENLABS_VOICE_ID")

# Audio cutting parameters (optional - only needed if using audio_cutter.py)
DEFAULT_MIN_SILENCE_LEN_PARAM = 2200  # ms
DEFAULT_MIN_TARGET_SILENCE_DURATION = 2.2  # seconds
DEFAULT_MAX_TARGET_SILENCE_DURATION = 10.0  # seconds
DEFAULT_NUM_DESIRED_CUTS = 3  # Results in 4 parts
DEFAULT_END_OF_WORD_BUFFER_MS = 500  # ms


def generate_audio_with_elevenlabs(script_text: str, output_dir: str, audio_title: str,
                                   enable_audio_cutting: bool = False,
                                   voice_id: str = None) -> Optional[str]:
    """
    Generates audio from script text using ElevenLabs API and saves it to a file.
    Optionally cuts the audio into parts based on silence (for multi-avatar videos).

    Args:
        script_text: The text to convert to speech (supports SSML tags like <break>).
        output_dir: The directory to save the generated audio file.
        audio_title: A title for naming the audio file.
        enable_audio_cutting: If True, attempts to cut audio into parts (requires audio_cutter.py).
        voice_id: Voice ID to use (if None, uses ELEVENLABS_VOICE_ID from environment).

    Returns:
        The path to the generated audio file, or None if generation failed.
        If audio cutting is enabled, cut parts are saved in a subdirectory.

    Example:
        >>> audio_path = generate_audio_with_elevenlabs(
        ...     script_text="Привет! Это тестовое аудио.",
        ...     output_dir="/path/to/output",
        ...     audio_title="test_video",
        ...     enable_audio_cutting=False
        ... )
        >>> if audio_path:
        ...     print(f"Audio saved to: {audio_path}")
    """
    logger.info(f"Attempting to generate audio with ElevenLabs for: {audio_title}")

    # Validate API credentials
    if not ELEVENLABS_API_KEY:
        logger.error("ELEVENLABS_API_KEY not found in environment variables.")
        return None
    
    # Используем переданный voice_id или из окружения
    selected_voice_id = voice_id or ELEVENLABS_VOICE_ID
    if not selected_voice_id:
        logger.error("Voice ID not found. Provide voice_id parameter or set ELEVENLABS_VOICE_ID in environment variables.")
        return None

    # ElevenLabs TTS API endpoint
    tts_url = f"https://api.elevenlabs.io/v1/text-to-speech/{selected_voice_id}"

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "xi-api-key": ELEVENLABS_API_KEY,
        "Accept-Language": "nl-NL,nl;q=0.9,en;q=0.8"
    }

    data = {
        "text": script_text,
        "model_id": "eleven_multilingual_v2",  # This model supports SSML and multiple languages
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75
        }
    }

    audio_path: Optional[str] = None

    try:
        # Make API request with timeout
        response = requests.post(tts_url, json=data, headers=headers, timeout=300)
        response.raise_for_status()  # Raise exception for HTTP errors

        audio_length_seconds: Optional[float] = None
        audio_bytes: Optional[bytes] = None
        content_type = response.headers.get("Content-Type", "")

        if "application/json" in content_type:
            payload = response.json()
            audio_b64 = payload.get("audio")
            audio_length_seconds = payload.get("audio_length_seconds")

            if audio_length_seconds is not None:
                logger.info("ElevenLabs reported duration: %.2f sec", audio_length_seconds)

            if not audio_b64:
                logger.error("Received JSON from ElevenLabs without 'audio' field.")
                return None

            try:
                audio_bytes = base64.b64decode(audio_b64)
            except Exception as exc:
                logger.error("Failed to decode ElevenLabs audio: %s", exc)
                return None
        else:
            # Fallback to streaming binary audio if server didn't return JSON
            logger.warning("Unexpected content type '%s'. Falling back to streaming audio.", content_type)
            stream_headers = headers.copy()
            stream_headers["Accept"] = "audio/mpeg"
            stream_response = requests.post(tts_url, json=data, headers=stream_headers, stream=True, timeout=300)
            stream_response.raise_for_status()
            audio_bytes = b"".join(chunk for chunk in stream_response.iter_content(chunk_size=8192) if chunk)

        # Create output directory if it doesn't exist
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        # Sanitize title for filename and limit length
        safe_title = "".join(c if c.isalnum() or c in (' ', '_') else '_' for c in audio_title).rstrip()
        safe_title = safe_title.replace(' ', '_')[:50]

        audio_filename = f"elevenlabs_audio_{safe_title}_{int(time.time())}.mp3"
        audio_path = os.path.join(output_dir, audio_filename)

        # Save audio file
        if not audio_bytes:
            logger.error("No audio data received from ElevenLabs.")
            return None

        with open(audio_path, 'wb') as f:
            f.write(audio_bytes)

        if audio_length_seconds is not None:
            # Сохраняем длительность рядом с аудио (в логах это уже видно)
            sidecar_path = Path(audio_path).with_suffix(".duration.txt")
            sidecar_path.write_text(f"{audio_length_seconds:.6f}", encoding="utf-8")

        logger.info(f"Successfully generated ElevenLabs audio and saved to {audio_path}")

        # Optional: Cut audio into parts for multi-avatar videos
        if enable_audio_cutting:
            try:
                # Import audio_cutter only if needed
                from .audio_cutter import cut_audio_file

                # Create subdirectory for audio parts
                parts_subdir_name = f"parts_{Path(audio_filename).stem}"
                parts_output_dir = os.path.join(output_dir, parts_subdir_name)
                Path(parts_output_dir).mkdir(parents=True, exist_ok=True)

                logger.info(f"Attempting to cut {audio_path} into parts, saving to {parts_output_dir}")

                # Cut audio into parts
                cut_audio_parts_paths = cut_audio_file(
                    audio_path,
                    parts_output_dir,
                    min_silence_len_param=DEFAULT_MIN_SILENCE_LEN_PARAM,
                    min_target_silence_duration=DEFAULT_MIN_TARGET_SILENCE_DURATION,
                    max_target_silence_duration=DEFAULT_MAX_TARGET_SILENCE_DURATION,
                    num_desired_cuts=DEFAULT_NUM_DESIRED_CUTS,
                    end_of_word_buffer_ms=DEFAULT_END_OF_WORD_BUFFER_MS
                )

                if cut_audio_parts_paths:
                    logger.info(f"Successfully cut audio into {len(cut_audio_parts_paths)} parts in {parts_output_dir}:")
                    for part_p in cut_audio_parts_paths:
                        logger.info(f"  - {part_p}")
                else:
                    logger.warning(f"Audio cutting did not produce parts for {audio_path}. Original audio is still available.")

            except ImportError:
                logger.warning("audio_cutter module not found. Skipping audio cutting. Original audio is still available.")
            except Exception as cutting_error:
                logger.warning(f"Error during audio cutting: {cutting_error}. Original audio is still available.")

        return audio_path  # Return path to the original audio file

    except requests.exceptions.HTTPError as http_err:
        error_detail = ""
        if 'response' in locals() and hasattr(response, 'text'):
            error_detail = f" - {response.text}"
        logger.error(f"ElevenLabs API request failed with HTTP error: {http_err}{error_detail}")
        return None
    except requests.exceptions.RequestException as req_err:
        logger.error(f"ElevenLabs API request error: {req_err}")
        return None
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}")
        # If audio was generated but cutting failed, still return the original audio
        if audio_path and os.path.exists(audio_path):
            logger.warning(f"Error occurred during post-processing for {audio_path}. Original audio is intact.")
            return audio_path
        return None


def main():
    """
    Example usage of the ElevenLabs audio generation function.
    For testing purposes only.
    """
    # Example script text (Russian)
    script_text = """
    Привет! Это тестовое аудио для проекта PROMME.
    <break time="0.5s"/>
    Мы генерируем видео визитки с помощью искусственного интеллекта.
    """

    # Output directory
    output_dir = "./test_audio_output"

    # Generate audio
    audio_path = generate_audio_with_elevenlabs(
        script_text=script_text,
        output_dir=output_dir,
        audio_title="promme_test",
        enable_audio_cutting=False  # Set to True if you want to test audio cutting
    )

    if audio_path:
        print(f"✓ Audio generated successfully: {audio_path}")
    else:
        print("✗ Audio generation failed. Check logs for details.")


if __name__ == "__main__":
    main()
