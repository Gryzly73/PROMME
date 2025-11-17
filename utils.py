"""
PROMME Video Generation - Utility Helper Functions

This module provides common utility functions for:
- File handling
- Data validation
- Text processing
- Timing estimation
"""

import os
import re
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)


# ==========================================
# FILE HANDLING UTILITIES
# ==========================================

def ensure_directory_exists(directory_path: str) -> bool:
    """
    Create directory if it doesn't exist.

    Args:
        directory_path: Path to directory

    Returns:
        bool: True if successful, False otherwise
    """
    try:
        Path(directory_path).mkdir(parents=True, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"Failed to create directory {directory_path}: {e}")
        return False


def sanitize_filename(filename: str, max_length: int = 50) -> str:
    """
    Sanitize filename by removing invalid characters.

    Args:
        filename: Original filename
        max_length: Maximum length of filename

    Returns:
        str: Sanitized filename
    """
    # Remove invalid characters
    sanitized = re.sub(r'[<>:"/\\|?*]', '', filename)

    # Replace spaces with underscores
    sanitized = sanitized.replace(' ', '_')

    # Remove any remaining non-alphanumeric characters (except underscores and hyphens)
    sanitized = re.sub(r'[^\w\-_\.]', '', sanitized)

    # Limit length
    if len(sanitized) > max_length:
        # Keep file extension
        name, ext = os.path.splitext(sanitized)
        name = name[:max_length - len(ext)]
        sanitized = name + ext

    return sanitized


def save_json(data: Dict, filepath: str) -> bool:
    """
    Save dictionary as JSON file.

    Args:
        data: Dictionary to save
        filepath: Output file path

    Returns:
        bool: True if successful, False otherwise
    """
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"Saved JSON to {filepath}")
        return True
    except Exception as e:
        logger.error(f"Failed to save JSON to {filepath}: {e}")
        return False


def load_json(filepath: str) -> Optional[Dict]:
    """
    Load JSON file.

    Args:
        filepath: Path to JSON file

    Returns:
        Dict or None: Loaded data or None if failed
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        logger.info(f"Loaded JSON from {filepath}")
        return data
    except Exception as e:
        logger.error(f"Failed to load JSON from {filepath}: {e}")
        return None


# ==========================================
# TEXT PROCESSING UTILITIES
# ==========================================

def estimate_speech_duration(text: str) -> float:
    """
    Estimate speech duration based on text length.

    Assumptions:
    - Average speaking rate: 150 words per minute (Russian)
    - Includes pauses from SSML tags

    Args:
        text: Text with or without SSML tags

    Returns:
        float: Estimated duration in seconds
    """
    # Remove SSML tags for word count
    clean_text = re.sub(r'<[^>]+>', '', text)

    # Count words
    words = len(clean_text.split())

    # Average speaking rate: 150 words/minute = 2.5 words/second
    base_duration = words / 2.5

    # Add duration from SSML break tags
    break_tags = re.findall(r'<break time="([\d.]+)s"/>', text)
    pause_duration = sum(float(t) for t in break_tags)

    total_duration = base_duration + pause_duration

    return round(total_duration, 1)


def validate_script_length(text: str, min_seconds: int = 15, max_seconds: int = 60) -> Tuple[bool, str]:
    """
    Validate that script length is within acceptable range.

    Args:
        text: Script text
        min_seconds: Minimum duration in seconds
        max_seconds: Maximum duration in seconds

    Returns:
        Tuple[bool, str]: (is_valid, message)
    """
    duration = estimate_speech_duration(text)

    if duration < min_seconds:
        return False, f"Script too short ({duration}s). Minimum: {min_seconds}s"
    elif duration > max_seconds:
        return False, f"Script too long ({duration}s). Maximum: {max_seconds}s"
    else:
        return True, f"Script length OK ({duration}s)"


def add_ssml_pauses(text: str, pause_duration: str = "0.5s") -> str:
    """
    Add SSML pause tags after sentences.

    Args:
        text: Plain text
        pause_duration: Duration of pause (e.g., "0.5s")

    Returns:
        str: Text with SSML pauses
    """
    # Add pauses after periods, exclamation marks, and question marks
    text = re.sub(r'([.!?])\s+', rf'\1\n<break time="{pause_duration}"/>\n', text)
    return text


def clean_text_for_speech(text: str) -> str:
    """
    Clean text for better speech synthesis.

    - Converts URLs to readable format
    - Expands common abbreviations
    - Removes special characters

    Args:
        text: Original text

    Returns:
        str: Cleaned text
    """
    # Convert URLs
    text = re.sub(r'https?://(?:www\.)?([^\s]+)', r'\1', text)

    # Common Russian abbreviations
    abbreviations = {
        'т.д.': 'так далее',
        'т.п.': 'тому подобное',
        'т.к.': 'так как',
        'т.е.': 'то есть',
        'др.': 'другие',
        'руб.': 'рублей',
        'тыс.': 'тысяч',
        'млн': 'миллионов'
    }

    for abbr, full in abbreviations.items():
        text = text.replace(abbr, full)

    return text


# ==========================================
# DATA VALIDATION UTILITIES
# ==========================================

def validate_email(email: str) -> bool:
    """Validate email address format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_url(url: str) -> bool:
    """Validate URL format."""
    pattern = r'^https?://[^\s]+$'
    return bool(re.match(pattern, url))


def validate_phone(phone: str) -> bool:
    """Validate Russian phone number format."""
    # Remove spaces, dashes, parentheses
    clean_phone = re.sub(r'[\s\-\(\)]', '', phone)

    # Check for Russian phone patterns
    patterns = [
        r'^\+7\d{10}$',  # +7XXXXXXXXXX
        r'^8\d{10}$',    # 8XXXXXXXXXX
        r'^7\d{10}$'     # 7XXXXXXXXXX
    ]

    return any(re.match(pattern, clean_phone) for pattern in patterns)


# ==========================================
# SCENARIO-SPECIFIC UTILITIES
# ==========================================

def get_scenario_requirements(scenario: str) -> Dict:
    """
    Get requirements for a specific scenario.

    Args:
        scenario: One of "job_seeker", "university", "employer"

    Returns:
        Dict: Scenario requirements
    """
    requirements = {
        "job_seeker": {
            "min_duration": 20,
            "max_duration": 30,
            "required_fields": ["name", "profession", "experience", "skills"],
            "optional_fields": ["additional_info", "contact_info"],
            "recommended_avatar": "professional_friendly"
        },
        "university": {
            "min_duration": 30,
            "max_duration": 45,
            "required_fields": ["institution_name", "description", "advantages"],
            "optional_fields": ["programs", "call_to_action", "website"],
            "recommended_avatar": "professional_formal"
        },
        "employer": {
            "min_duration": 30,
            "max_duration": 45,
            "required_fields": ["company_name", "industry", "description", "benefits"],
            "optional_fields": ["open_positions", "call_to_action", "website"],
            "recommended_avatar": "professional_corporate"
        }
    }

    return requirements.get(scenario, {})


def validate_scenario_data(scenario: str, user_data: Dict) -> Tuple[bool, str]:
    """
    Validate user data for a specific scenario.

    Args:
        scenario: One of "job_seeker", "university", "employer"
        user_data: User-provided data

    Returns:
        Tuple[bool, str]: (is_valid, error_message)
    """
    requirements = get_scenario_requirements(scenario)

    if not requirements:
        return False, f"Unknown scenario: {scenario}"

    # Check required fields
    for field in requirements["required_fields"]:
        if field not in user_data or not user_data[field]:
            return False, f"Missing required field: {field}"

    # Scenario-specific validation
    if scenario == "job_seeker":
        if not isinstance(user_data.get("skills"), list):
            return False, "Field 'skills' must be a list"
        if len(user_data.get("skills", [])) < 2:
            return False, "Please provide at least 2 skills"

    elif scenario in ["university", "employer"]:
        advantages_field = "advantages" if scenario == "university" else "benefits"
        if not isinstance(user_data.get(advantages_field), list):
            return False, f"Field '{advantages_field}' must be a list"
        if len(user_data.get(advantages_field, [])) < 2:
            return False, f"Please provide at least 2 {advantages_field}"

    return True, ""


# ==========================================
# TIMING AND SCHEDULING UTILITIES
# ==========================================

def generate_timestamp() -> str:
    """Generate timestamp string for filenames."""
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def estimate_processing_time(scenario: str, enable_audio_cutting: bool = False) -> int:
    """
    Estimate total processing time in seconds.

    Args:
        scenario: Scenario type
        enable_audio_cutting: Whether audio cutting is enabled

    Returns:
        int: Estimated time in seconds
    """
    base_times = {
        "audio_generation": 10,  # ElevenLabs TTS
        "audio_upload": 5,       # Upload to HeyGen
        "video_generation": 600, # HeyGen processing (10 minutes average)
        "audio_cutting": 15      # Optional audio cutting
    }

    total = (
        base_times["audio_generation"] +
        base_times["audio_upload"] +
        base_times["video_generation"]
    )

    if enable_audio_cutting:
        total += base_times["audio_cutting"]

    return total


# ==========================================
# ERROR HANDLING UTILITIES
# ==========================================

def format_error_message(error: Exception, context: str = "") -> str:
    """
    Format error message for user display.

    Args:
        error: Exception object
        context: Additional context

    Returns:
        str: Formatted error message
    """
    error_type = type(error).__name__
    error_msg = str(error)

    if context:
        return f"[{context}] {error_type}: {error_msg}"
    else:
        return f"{error_type}: {error_msg}"


# ==========================================
# EXAMPLE USAGE
# ==========================================

if __name__ == "__main__":
    # Test text processing
    print("="*60)
    print("TEXT PROCESSING TESTS")
    print("="*60)

    test_script = """
    Здравствуйте! Меня зовут Иван.
    <break time="0.5s"/>
    Я Python разработчик с опытом 5 лет.
    <break time="0.3s"/>
    Мои навыки: Python, Django, PostgreSQL.
    """

    duration = estimate_speech_duration(test_script)
    print(f"Estimated duration: {duration} seconds")

    is_valid, msg = validate_script_length(test_script, 15, 60)
    print(f"Length validation: {msg}")

    # Test filename sanitization
    print("\n" + "="*60)
    print("FILENAME SANITIZATION TEST")
    print("="*60)

    dirty_filename = "Иван Петров: Python<>Developer/Video?.mp4"
    clean_filename = sanitize_filename(dirty_filename)
    print(f"Original: {dirty_filename}")
    print(f"Sanitized: {clean_filename}")

    # Test scenario validation
    print("\n" + "="*60)
    print("SCENARIO VALIDATION TEST")
    print("="*60)

    test_data = {
        "name": "Иван Петров",
        "profession": "Python разработчик",
        "experience": "5 лет",
        "skills": ["Python", "Django"]
    }

    is_valid, msg = validate_scenario_data("job_seeker", test_data)
    print(f"Validation result: {msg}")

    # Test timing estimation
    print("\n" + "="*60)
    print("PROCESSING TIME ESTIMATION")
    print("="*60)

    estimated_time = estimate_processing_time("job_seeker", enable_audio_cutting=False)
    print(f"Estimated processing time: {estimated_time} seconds ({estimated_time//60} minutes)")
