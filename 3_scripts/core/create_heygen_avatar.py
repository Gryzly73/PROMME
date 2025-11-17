"""
HeyGen Avatar Creation Module

This module provides functionality to create custom avatars in HeyGen via API.
Avatars can be created from video uploads (Instant Avatar) or from photos.

For PROMME: This allows users to create personalized avatars for their video business cards.
"""

import os
import requests
import time
import logging
from typing import Optional, Dict
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_instant_avatar_from_video(
    api_key: str,
    video_path: str,
    avatar_name: str,
    gender: str = "neutral"  # "male", "female", "neutral"
) -> Optional[str]:
    """
    Create an Instant Avatar in HeyGen from a video file.
    
    Instant Avatar requires a 2-minute video of a person speaking.
    The video should have:
    - Good lighting
    - Neutral background
    - Person looking at camera
    - Clear audio
    
    Args:
        api_key: HeyGen API key
        video_path: Path to video file (MP4 recommended)
        avatar_name: Name for the avatar
        gender: Gender of the avatar ("male", "female", "neutral")
        
    Returns:
        Avatar ID if successful, None otherwise
        
    Note: This process may take several minutes as HeyGen processes the video.
    """
    if not api_key:
        logger.error("HeyGen API key is required")
        return None
    
    if not os.path.exists(video_path):
        logger.error(f"Video file not found: {video_path}")
        return None
    
    # HeyGen API endpoint for creating Instant Avatar
    # Note: This endpoint may need to be verified with latest HeyGen API documentation
    url = "https://api.heygen.com/v1/avatar.create"
    
    headers = {
        "X-Api-Key": api_key
    }
    
    # Prepare multipart form data
    files = {
        "video": (os.path.basename(video_path), open(video_path, "rb"), "video/mp4")
    }
    
    data = {
        "name": avatar_name,
        "gender": gender
    }
    
    try:
        logger.info(f"Creating Instant Avatar '{avatar_name}' from video: {video_path}")
        response = requests.post(url, headers=headers, files=files, data=data, timeout=300)
        response.raise_for_status()
        
        result = response.json()
        
        # HeyGen API response structure may vary
        if "data" in result:
            avatar_id = result["data"].get("avatar_id") or result["data"].get("id")
            if avatar_id:
                logger.info(f"✓ Avatar created successfully. Avatar ID: {avatar_id}")
                return avatar_id
        
        # Alternative response format
        if "avatar_id" in result:
            logger.info(f"✓ Avatar created successfully. Avatar ID: {result['avatar_id']}")
            return result["avatar_id"]
        
        logger.error(f"Unexpected response format: {result}")
        return None
        
    except requests.exceptions.HTTPError as http_err:
        error_detail = ""
        if hasattr(http_err.response, 'text'):
            error_detail = f" - {http_err.response.text}"
        logger.error(f"HeyGen API request failed: {http_err}{error_detail}")
        return None
    except requests.exceptions.RequestException as req_err:
        logger.error(f"HeyGen API request error: {req_err}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error creating avatar: {e}")
        return None
    finally:
        if 'files' in locals():
            files["video"][1].close()


def create_avatar_from_photo(
    api_key: str,
    photo_path: str,
    avatar_name: str
) -> Optional[str]:
    """
    Create an avatar in HeyGen from a photo/image.
    
    This is typically a simpler avatar (photo-to-avatar) compared to Instant Avatar.
    
    Args:
        api_key: HeyGen API key
        photo_path: Path to photo file (JPG, PNG)
        avatar_name: Name for the avatar
        
    Returns:
        Avatar ID if successful, None otherwise
    """
    if not api_key:
        logger.error("HeyGen API key is required")
        return None
    
    if not os.path.exists(photo_path):
        logger.error(f"Photo file not found: {photo_path}")
        return None
    
    # HeyGen API endpoint for creating avatar from photo
    url = "https://api.heygen.com/v1/avatar.create_from_photo"
    
    headers = {
        "X-Api-Key": api_key
    }
    
    # Determine content type
    photo_ext = Path(photo_path).suffix.lower()
    content_type = "image/jpeg" if photo_ext in [".jpg", ".jpeg"] else "image/png"
    
    files = {
        "photo": (os.path.basename(photo_path), open(photo_path, "rb"), content_type)
    }
    
    data = {
        "name": avatar_name
    }
    
    try:
        logger.info(f"Creating avatar '{avatar_name}' from photo: {photo_path}")
        response = requests.post(url, headers=headers, files=files, data=data, timeout=300)
        response.raise_for_status()
        
        result = response.json()
        
        if "data" in result:
            avatar_id = result["data"].get("avatar_id") or result["data"].get("id")
            if avatar_id:
                logger.info(f"✓ Avatar created successfully. Avatar ID: {avatar_id}")
                return avatar_id
        
        if "avatar_id" in result:
            logger.info(f"✓ Avatar created successfully. Avatar ID: {result['avatar_id']}")
            return result["avatar_id"]
        
        logger.error(f"Unexpected response format: {result}")
        return None
        
    except requests.exceptions.HTTPError as http_err:
        error_detail = ""
        if hasattr(http_err.response, 'text'):
            error_detail = f" - {http_err.response.text}"
        logger.error(f"HeyGen API request failed: {http_err}{error_detail}")
        return None
    except requests.exceptions.RequestException as req_err:
        logger.error(f"HeyGen API request error: {req_err}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error creating avatar: {e}")
        return None
    finally:
        if 'files' in locals():
            files["photo"][1].close()


def check_avatar_status(api_key: str, avatar_id: str) -> Dict:
    """
    Check the status of an avatar creation process.
    
    Args:
        api_key: HeyGen API key
        avatar_id: Avatar ID to check
        
    Returns:
        Dictionary with status information:
        {
            "status": "processing" | "completed" | "failed",
            "avatar_id": "...",
            "message": "..."
        }
    """
    if not api_key or not avatar_id:
        return {"status": "error", "message": "Missing API key or avatar ID"}
    
    url = f"https://api.heygen.com/v1/avatar.status?avatar_id={avatar_id}"
    headers = {"X-Api-Key": api_key}
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        return result.get("data", result)
        
    except Exception as e:
        logger.error(f"Error checking avatar status: {e}")
        return {"status": "error", "message": str(e)}


def main():
    """Example usage of avatar creation functions."""
    import sys
    from dotenv import load_dotenv
    
    # Load environment variables
    env_path = Path(__file__).parent.parent / "config" / ".env"
    load_dotenv(env_path)
    
    api_key = os.environ.get("HEYGEN_API_KEY")
    
    if not api_key:
        print("⚠️  HEYGEN_API_KEY not found in environment variables")
        print("Please set it in your .env file or export it.")
        return
    
    if len(sys.argv) < 3:
        print("Usage:")
        print("  python create_heygen_avatar.py video <video_path> <avatar_name>")
        print("  python create_heygen_avatar.py photo <photo_path> <avatar_name>")
        print("\nExample:")
        print("  python create_heygen_avatar.py video ./my_video.mp4 'My Avatar'")
        print("  python create_heygen_avatar.py photo ./my_photo.jpg 'Photo Avatar'")
        return
    
    method = sys.argv[1]
    file_path = sys.argv[2]
    avatar_name = sys.argv[3] if len(sys.argv) > 3 else "PROMME Avatar"
    
    if method == "video":
        avatar_id = create_instant_avatar_from_video(api_key, file_path, avatar_name)
    elif method == "photo":
        avatar_id = create_avatar_from_photo(api_key, file_path, avatar_name)
    else:
        print(f"Unknown method: {method}. Use 'video' or 'photo'")
        return
    
    if avatar_id:
        print(f"\n✓ Success! Avatar created with ID: {avatar_id}")
        print(f"\nAdd this to your .env file:")
        print(f"HEYGEN_AVATAR_ID_1={avatar_id}")
    else:
        print("\n✗ Avatar creation failed. Check logs for details.")


if __name__ == "__main__":
    main()

