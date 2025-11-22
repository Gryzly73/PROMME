"""
Utility module for fetching available resources from API providers.

This module provides functions to automatically retrieve:
- ElevenLabs Voice IDs (list of available voices)
- HeyGen Avatar IDs (list of available avatars, including custom created ones)

Usage:
    from core.get_api_resources import (
        get_elevenlabs_voices,
        get_heygen_avatars,
        get_custom_heygen_avatars,
        get_heygen_avatar_by_id
    )
    
    # Get all available voices
    voices = get_elevenlabs_voices(api_key)
    for voice in voices:
        print(f"Voice: {voice['name']}, ID: {voice['voice_id']}")
    
    # Get all available avatars (including pre-built and custom)
    avatars = get_heygen_avatars(api_key)
    
    # Get only your custom created avatars
    custom_avatars = get_custom_heygen_avatars(api_key)
    for avatar in custom_avatars:
        print(f"Custom Avatar: {avatar['name']}, ID: {avatar['avatar_id']}")
    
    # Get specific avatar by ID
    avatar_info = get_heygen_avatar_by_id(api_key, "avatar_id_here")
"""

import os
import requests
import logging
from typing import List, Dict, Optional

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_elevenlabs_voices(api_key: str) -> List[Dict]:
    """
    Get list of available voices from ElevenLabs API.
    
    Args:
        api_key: ElevenLabs API key
        
    Returns:
        List of dictionaries with voice information:
        [
            {
                "voice_id": "string",
                "name": "string",
                "category": "string",
                "description": "string",
                "labels": {...},
                "preview_url": "string"
            },
            ...
        ]
        
    Example:
        >>> voices = get_elevenlabs_voices("sk_...")
        >>> russian_voices = [v for v in voices if 'russian' in v.get('labels', {}).get('language', '').lower()]
        >>> print(f"Found {len(russian_voices)} Russian voices")
    """
    if not api_key:
        logger.error("ElevenLabs API key is required")
        return []
    
    url = "https://api.elevenlabs.io/v1/voices"
    headers = {
        "Accept": "application/json",
        "xi-api-key": api_key,
        "User-Agent": "PROMME-Video-Generator/1.0",
        # Явно указываем язык, соответствующий региону IP (Netherlands)
        # Это помогает избежать несоответствия между IP и языковыми настройками
        "Accept-Language": "nl-NL,nl;q=0.9,en;q=0.8"
    }
    
    try:
        logger.info("Fetching voices from ElevenLabs API...")
        response = requests.get(url, headers=headers, timeout=30)
        
        # Проверяем статус код перед парсингом JSON
        if response.status_code == 403:
            # Проверяем, не перенаправляет ли нас на страницу помощи
            if "help.elevenlabs.io" in response.url or "challenge" in response.text.lower():
                logger.error("403 Forbidden: API key may be invalid or blocked by Cloudflare")
                logger.error("Possible causes:")
                logger.error("  1. Invalid or expired API key")
                logger.error("  2. API key doesn't have access to voices endpoint")
                logger.error("  3. Cloudflare protection blocking the request")
                logger.error("  4. Try using the web interface: https://elevenlabs.io/")
                return []
        
        response.raise_for_status()
        
        data = response.json()
        voices = data.get("voices", [])
        
        logger.info(f"Successfully retrieved {len(voices)} voices from ElevenLabs")
        return voices
        
    except requests.exceptions.HTTPError as http_err:
        error_detail = ""
        if hasattr(http_err.response, 'text'):
            error_detail = f" - {http_err.response.text}"
        logger.error(f"ElevenLabs API request failed: {http_err}{error_detail}")
        return []
    except requests.exceptions.RequestException as req_err:
        logger.error(f"ElevenLabs API request error: {req_err}")
        return []
    except Exception as e:
        logger.error(f"Unexpected error fetching ElevenLabs voices: {e}")
        return []


def get_elevenlabs_voice_by_name(api_key: str, voice_name: str) -> Optional[Dict]:
    """
    Get a specific voice by name (case-insensitive partial match).
    
    Args:
        api_key: ElevenLabs API key
        voice_name: Name or partial name of the voice to find
        
    Returns:
        Voice dictionary if found, None otherwise
    """
    voices = get_elevenlabs_voices(api_key)
    voice_name_lower = voice_name.lower()
    
    for voice in voices:
        if voice_name_lower in voice.get("name", "").lower():
            return voice
    
    return None


def get_elevenlabs_russian_voices(api_key: str) -> List[Dict]:
    """
    Get list of Russian voices from ElevenLabs.
    
    Args:
        api_key: ElevenLabs API key
        
    Returns:
        List of Russian voice dictionaries
    """
    voices = get_elevenlabs_voices(api_key)
    russian_voices = []
    
    for voice in voices:
        labels = voice.get("labels", {})
        language = labels.get("language", "").lower()
        accent = labels.get("accent", "").lower()
        
        # Check if voice is Russian
        if "russian" in language or "russian" in accent or "ru" in language:
            russian_voices.append(voice)
    
    return russian_voices


def get_heygen_avatars(api_key: str) -> List[Dict]:
    """
    Get list of available avatars from HeyGen API.
    
    Args:
        api_key: HeyGen API key
        
    Returns:
        List of dictionaries with avatar information:
        [
            {
                "avatar_id": "string",
                "name": "string",
                "preview_url": "string",
                ...
            },
            ...
        ]
        
    Note: HeyGen API endpoint may vary. This uses the standard avatar listing endpoint.
    """
    if not api_key:
        logger.error("HeyGen API key is required")
        return []
    
    # HeyGen API endpoint for listing avatars
    # Правильный endpoint: v2/avatars (v1/avatar.list возвращает 403)
    url = "https://api.heygen.com/v2/avatars"
    headers = {
        "X-Api-Key": api_key,
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    
    try:
        logger.info("Fetching avatars from HeyGen API...")
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        
        # HeyGen API v2/avatars возвращает список напрямую
        # Структура: [{"avatar_id": "...", "avatar_name": "...", ...}, ...]
        if isinstance(data, list):
            avatars = data
        elif "data" in data:
            avatars = data["data"] if isinstance(data["data"], list) else data["data"].get("avatars", [])
        elif "avatars" in data:
            avatars = data["avatars"] if isinstance(data["avatars"], list) else []
        else:
            avatars = []
        
        logger.info(f"Successfully retrieved {len(avatars)} avatars from HeyGen")
        return avatars
        
    except requests.exceptions.HTTPError as http_err:
        error_detail = ""
        if hasattr(http_err.response, 'text'):
            error_detail = f" - {http_err.response.text}"
        logger.error(f"HeyGen API request failed: {http_err}{error_detail}")
        
        # Try alternative endpoint format (fallback)
        logger.info("Trying alternative HeyGen endpoint (v1/avatar.list)...")
        try:
            alt_url = "https://api.heygen.com/v1/avatar.list"
            alt_response = requests.get(alt_url, headers=headers, timeout=30)
            alt_response.raise_for_status()
            alt_data = alt_response.json()
            
            if "data" in alt_data:
                avatars = alt_data["data"] if isinstance(alt_data["data"], list) else alt_data["data"].get("avatars", [])
            else:
                avatars = alt_data if isinstance(alt_data, list) else []
            
            logger.info(f"Successfully retrieved {len(avatars)} avatars from HeyGen (alternative endpoint)")
            return avatars
        except Exception as alt_err:
            logger.error(f"Alternative endpoint also failed: {alt_err}")
            return []
            
    except requests.exceptions.RequestException as req_err:
        logger.error(f"HeyGen API request error: {req_err}")
        return []
    except Exception as e:
        logger.error(f"Unexpected error fetching HeyGen avatars: {e}")
        return []


def get_heygen_avatar_by_name(api_key: str, avatar_name: str) -> Optional[Dict]:
    """
    Get a specific avatar by name (case-insensitive partial match).
    
    Args:
        api_key: HeyGen API key
        avatar_name: Name or partial name of the avatar to find
        
    Returns:
        Avatar dictionary if found, None otherwise
    """
    avatars = get_heygen_avatars(api_key)
    avatar_name_lower = avatar_name.lower()
    
    for avatar in avatars:
        name = avatar.get("name", "") or avatar.get("avatar_name", "")
        if avatar_name_lower in name.lower():
            return avatar
    
    return None


def get_heygen_avatar_by_id(api_key: str, avatar_id: str) -> Optional[Dict]:
    """
    Get information about a specific avatar by its ID.
    
    Args:
        api_key: HeyGen API key
        avatar_id: Avatar ID to retrieve
        
    Returns:
        Avatar dictionary with full information, None if not found
    """
    if not api_key or not avatar_id:
        logger.error("API key and avatar ID are required")
        return None
    
    # Try to get avatar info directly from API
    url = f"https://api.heygen.com/v1/avatar.get?avatar_id={avatar_id}"
    headers = {
        "X-Api-Key": api_key,
        "Content-Type": "application/json"
    }
    
    try:
        logger.info(f"Fetching avatar info for ID: {avatar_id}")
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        
        # Handle different response formats
        if "data" in result:
            avatar = result["data"]
            if isinstance(avatar, dict):
                return avatar
        elif isinstance(result, dict) and "avatar_id" in result:
            return result
        
        # If direct API call doesn't work, search in list
        logger.info("Direct API call failed, searching in avatar list...")
        avatars = get_heygen_avatars(api_key)
        for avatar in avatars:
            current_id = avatar.get("avatar_id") or avatar.get("id")
            if current_id == avatar_id:
                return avatar
        
        return None
        
    except requests.exceptions.HTTPError as http_err:
        # If direct endpoint doesn't exist, search in list
        logger.info("Direct avatar endpoint not available, searching in list...")
        avatars = get_heygen_avatars(api_key)
        for avatar in avatars:
            current_id = avatar.get("avatar_id") or avatar.get("id")
            if current_id == avatar_id:
                return avatar
        return None
    except Exception as e:
        logger.error(f"Error fetching avatar by ID: {e}")
        # Fallback to list search
        avatars = get_heygen_avatars(api_key)
        for avatar in avatars:
            current_id = avatar.get("avatar_id") or avatar.get("id")
            if current_id == avatar_id:
                return avatar
        return None


def get_custom_heygen_avatars(api_key: str) -> List[Dict]:
    """
    Get list of custom avatars created by the user (not pre-built avatars).
    
    This function filters avatars to return only those created by the user.
    HeyGen typically marks custom avatars differently (e.g., "is_custom", "type", "source" fields).
    
    Args:
        api_key: HeyGen API key
        
    Returns:
        List of custom avatar dictionaries
    """
    all_avatars = get_heygen_avatars(api_key)
    custom_avatars = []
    
    for avatar in all_avatars:
        # Check various fields that might indicate a custom avatar
        is_custom = (
            avatar.get("is_custom", False) or
            avatar.get("type") == "custom" or
            avatar.get("source") == "user" or
            avatar.get("created_by_user", False) or
            # If avatar has a creation date, it's likely custom
            "created_at" in avatar or "created" in avatar or
            # Custom avatars often have specific naming patterns or metadata
            avatar.get("category") == "custom"
        )
        
        # Also check if it's NOT a pre-built avatar
        is_prebuilt = (
            avatar.get("is_prebuilt", False) or
            avatar.get("type") == "prebuilt" or
            avatar.get("source") == "library"
        )
        
        if is_custom or (not is_prebuilt and avatar.get("name")):
            custom_avatars.append(avatar)
    
    logger.info(f"Found {len(custom_avatars)} custom avatars out of {len(all_avatars)} total")
    return custom_avatars


def print_available_resources():
    """
    Convenience function to print all available resources.
    Useful for interactive setup or debugging.
    """
    from dotenv import load_dotenv
    
    # Load environment variables
    env_path = os.path.join(os.path.dirname(__file__), "..", "config", ".env")
    load_dotenv(env_path)
    
    elevenlabs_key = os.environ.get("ELEVENLABS_API_KEY")
    heygen_key = os.environ.get("HEYGEN_API_KEY")
    
    print("=" * 60)
    print("AVAILABLE API RESOURCES")
    print("=" * 60)
    
    # ElevenLabs Voices
    if elevenlabs_key:
        print("\n📢 ELEVENLABS VOICES:")
        print("-" * 60)
        voices = get_elevenlabs_voices(elevenlabs_key)
        
        if voices:
            for i, voice in enumerate(voices, 1):
                voice_id = voice.get("voice_id", "N/A")
                name = voice.get("name", "Unnamed")
                category = voice.get("category", "N/A")
                labels = voice.get("labels", {})
                language = labels.get("language", "N/A")
                
                print(f"{i}. {name}")
                print(f"   ID: {voice_id}")
                print(f"   Category: {category}, Language: {language}")
        else:
            print("No voices found or API error occurred")
        
        # Show Russian voices separately
        russian_voices = get_elevenlabs_russian_voices(elevenlabs_key)
        if russian_voices:
            print(f"\n🇷🇺 RUSSIAN VOICES ({len(russian_voices)} found):")
            for voice in russian_voices:
                print(f"   - {voice.get('name')} (ID: {voice.get('voice_id')})")
    else:
        print("\n⚠️  ELEVENLABS_API_KEY not found in environment")
    
    # HeyGen Avatars
    if heygen_key:
        print("\n\n🎭 HEYGEN AVATARS:")
        print("-" * 60)
        avatars = get_heygen_avatars(heygen_key)
        
        if avatars:
            # Show custom avatars first
            custom_avatars = get_custom_heygen_avatars(heygen_key)
            if custom_avatars:
                print(f"\n✨ YOUR CUSTOM AVATARS ({len(custom_avatars)}):")
                for i, avatar in enumerate(custom_avatars, 1):
                    avatar_id = avatar.get("avatar_id") or avatar.get("id", "N/A")
                    name = avatar.get("name") or avatar.get("avatar_name", "Unnamed")
                    avatar_type = avatar.get("type", "custom")
                    print(f"  {i}. {name} (ID: {avatar_id}, Type: {avatar_type})")
            
            # Show all avatars
            print(f"\n📋 ALL AVAILABLE AVATARS ({len(avatars)}):")
            for i, avatar in enumerate(avatars, 1):
                avatar_id = avatar.get("avatar_id") or avatar.get("id", "N/A")
                name = avatar.get("name") or avatar.get("avatar_name", "Unnamed")
                is_custom = avatar in custom_avatars if custom_avatars else False
                marker = "✨" if is_custom else "  "
                print(f"{marker} {i}. {name} (ID: {avatar_id})")
        else:
            print("No avatars found or API error occurred")
    else:
        print("\n⚠️  HEYGEN_API_KEY not found in environment")
    
    print("\n" + "=" * 60)
    print("To use these IDs, add them to your .env file:")
    print("ELEVENLABS_VOICE_ID=<voice_id_from_above>")
    print("HEYGEN_AVATAR_ID_1=<avatar_id_from_above>")
    print("=" * 60)


def main():
    """Main function for command-line usage."""
    print_available_resources()


if __name__ == "__main__":
    main()

