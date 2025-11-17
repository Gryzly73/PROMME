"""
Setup script to automatically configure .env file with API resources.

This script:
1. Reads API keys from existing .env or prompts for them
2. Fetches available voices from ElevenLabs
3. Fetches available avatars from HeyGen
4. Allows user to select which ones to use
5. Updates .env file with selected IDs

Usage:
    python setup_env.py
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv, set_key, find_dotenv

# Add core directory to path
sys.path.insert(0, str(Path(__file__).parent / "core"))
from get_api_resources import (
    get_elevenlabs_voices,
    get_elevenlabs_russian_voices,
    get_heygen_avatars
)


def get_env_path():
    """Get path to .env file."""
    config_dir = Path(__file__).parent / "config"
    env_path = config_dir / ".env"
    
    # Create .env from example if it doesn't exist
    if not env_path.exists():
        example_path = config_dir / "env.example"
        if example_path.exists():
            print(f"Creating .env from {example_path.name}...")
            env_path.write_text(example_path.read_text())
        else:
            env_path.touch()
    
    return env_path


def get_or_prompt_api_key(env_path, key_name, description):
    """Get API key from .env or prompt user for it."""
    load_dotenv(env_path)
    current_key = os.environ.get(key_name)
    
    if current_key and current_key not in ["your_api_key_here", ""]:
        print(f"✓ Found {key_name} in .env")
        return current_key
    
    print(f"\n{description}")
    print(f"Enter your {key_name} (or press Enter to skip):")
    new_key = input().strip()
    
    if new_key:
        set_key(str(env_path), key_name, new_key)
        print(f"✓ Saved {key_name} to .env")
        return new_key
    
    return None


def select_voice(voices, russian_voices=None):
    """Let user select a voice from the list."""
    if not voices:
        return None
    
    print("\n" + "=" * 60)
    print("AVAILABLE ELEVENLABS VOICES:")
    print("=" * 60)
    
    # Show Russian voices first if available
    if russian_voices:
        print("\n🇷🇺 RECOMMENDED: Russian Voices (for PROMME):")
        for i, voice in enumerate(russian_voices, 1):
            voice_id = voice.get("voice_id", "N/A")
            name = voice.get("name", "Unnamed")
            print(f"  {i}. {name} (ID: {voice_id})")
    
    print("\n📢 All Available Voices:")
    for i, voice in enumerate(voices, 1):
        voice_id = voice.get("voice_id", "N/A")
        name = voice.get("name", "Unnamed")
        category = voice.get("category", "N/A")
        labels = voice.get("labels", {})
        language = labels.get("language", "N/A")
        
        is_russian = russian_voices and voice in russian_voices
        marker = "🇷🇺" if is_russian else "  "
        
        print(f"{marker} {i}. {name}")
        print(f"     ID: {voice_id} | Category: {category} | Language: {language}")
    
    print("\nEnter the number of the voice to use (or press Enter to skip):")
    try:
        choice = input().strip()
        if not choice:
            return None
        
        index = int(choice) - 1
        if 0 <= index < len(voices):
            selected = voices[index]
            return selected.get("voice_id")
        else:
            print("Invalid selection")
            return None
    except ValueError:
        print("Invalid input")
        return None


def select_avatars(avatars):
    """Let user select avatars from the list."""
    if not avatars:
        return None, None
    
    print("\n" + "=" * 60)
    print("AVAILABLE HEYGEN AVATARS:")
    print("=" * 60)
    
    for i, avatar in enumerate(avatars, 1):
        avatar_id = avatar.get("avatar_id") or avatar.get("id", "N/A")
        name = avatar.get("name") or avatar.get("avatar_name", "Unnamed")
        print(f"  {i}. {name} (ID: {avatar_id})")
    
    print("\nEnter the number of the first avatar (or press Enter to skip):")
    try:
        choice1 = input().strip()
        if not choice1:
            return None, None
        
        index1 = int(choice1) - 1
        if not (0 <= index1 < len(avatars)):
            print("Invalid selection")
            return None, None
        
        avatar_id_1 = avatars[index1].get("avatar_id") or avatars[index1].get("id")
        
        print("Enter the number of the second avatar (optional, press Enter to skip):")
        choice2 = input().strip()
        avatar_id_2 = None
        
        if choice2:
            index2 = int(choice2) - 1
            if 0 <= index2 < len(avatars):
                avatar_id_2 = avatars[index2].get("avatar_id") or avatars[index2].get("id")
        
        return avatar_id_1, avatar_id_2
    except ValueError:
        print("Invalid input")
        return None, None


def main():
    """Main setup function."""
    print("=" * 60)
    print("PROMME API RESOURCES SETUP")
    print("=" * 60)
    print("\nThis script will help you configure your .env file with")
    print("API keys and automatically fetch Voice IDs and Avatar IDs.")
    print()
    
    env_path = get_env_path()
    print(f"Using .env file: {env_path}")
    
    # Get API keys
    elevenlabs_key = get_or_prompt_api_key(
        env_path,
        "ELEVENLABS_API_KEY",
        "\n📢 ELEVENLABS API KEY"
    )
    
    heygen_key = get_or_prompt_api_key(
        env_path,
        "HEYGEN_API_KEY",
        "\n🎭 HEYGEN API KEY"
    )
    
    # Fetch and select resources
    if elevenlabs_key:
        print("\nFetching voices from ElevenLabs...")
        voices = get_elevenlabs_voices(elevenlabs_key)
        russian_voices = get_elevenlabs_russian_voices(elevenlabs_key)
        
        if voices:
            voice_id = select_voice(voices, russian_voices)
            if voice_id:
                set_key(str(env_path), "ELEVENLABS_VOICE_ID", voice_id)
                print(f"✓ Saved ELEVENLABS_VOICE_ID: {voice_id}")
        else:
            print("⚠️  Could not fetch voices. Check your API key.")
    else:
        print("⚠️  Skipping ElevenLabs voice selection (no API key)")
    
    if heygen_key:
        print("\nFetching avatars from HeyGen...")
        avatars = get_heygen_avatars(heygen_key)
        
        if avatars:
            avatar_id_1, avatar_id_2 = select_avatars(avatars)
            if avatar_id_1:
                set_key(str(env_path), "HEYGEN_AVATAR_ID_1", avatar_id_1)
                print(f"✓ Saved HEYGEN_AVATAR_ID_1: {avatar_id_1}")
            if avatar_id_2:
                set_key(str(env_path), "HEYGEN_AVATAR_ID_2", avatar_id_2)
                print(f"✓ Saved HEYGEN_AVATAR_ID_2: {avatar_id_2}")
        else:
            print("⚠️  Could not fetch avatars. Check your API key.")
            print("   Note: HeyGen API endpoint may need verification.")
    else:
        print("⚠️  Skipping HeyGen avatar selection (no API key)")
    
    print("\n" + "=" * 60)
    print("SETUP COMPLETE!")
    print("=" * 60)
    print(f"\nYour .env file has been updated: {env_path}")
    print("\nYou can now run the video generation scripts.")


if __name__ == "__main__":
    main()

