"""
PROMME Video Generation - Complete Workflow Example

This script demonstrates the complete end-to-end workflow for generating
a video business card using the PROMME system.

Usage:
    python example_complete_workflow.py

Requirements:
    - .env file configured with API keys (see config/.env.example)
    - ffmpeg installed (for audio processing)
    - All dependencies installed (pip install -r config/requirements.txt)
"""

import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from generate_audio import generate_audio_with_elevenlabs
from generate_heygen_video import (
    upload_audio_file,
    generate_video_with_multiple_avatars,
    check_video_status
)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
env_path = Path(__file__).parent.parent / "config" / ".env"
load_dotenv(env_path)


def validate_environment():
    """Validate that all required environment variables are set."""
    required_vars = [
        "ELEVENLABS_API_KEY",
        "ELEVENLABS_VOICE_ID",
        "HEYGEN_API_KEY",
        "HEYGEN_AVATAR_ID_1"
    ]

    missing = []
    for var in required_vars:
        if not os.environ.get(var):
            missing.append(var)

    if missing:
        logger.error(f"Missing required environment variables: {', '.join(missing)}")
        logger.error("Please configure your .env file based on .env.example")
        return False

    logger.info("✓ All required environment variables are set")
    return True


def generate_script_from_template(user_data, scenario):
    """
    Generate a video script from user data and scenario template.

    Args:
        user_data: Dictionary with user information
        scenario: One of "university", "job_seeker", "employer"

    Returns:
        str: Generated script with SSML tags
    """
    if scenario == "job_seeker":
        script = f"""
Здравствуйте! Меня зовут {user_data['name']}.
<break time="0.5s"/>
Я {user_data['profession']} с опытом работы {user_data['experience']}.
<break time="0.3s"/>
Мои ключевые навыки: {', '.join(user_data['skills'][:3])}.
<break time="0.5s"/>
{user_data.get('additional_info', 'Готов к новым вызовам и интересным проектам!')}
<break time="0.3s"/>
Свяжитесь со мной для обсуждения возможностей сотрудничества.
"""

    elif scenario == "university":
        script = f"""
Добро пожаловать в {user_data['institution_name']}!
<break time="0.5s"/>
{user_data['description']}
<break time="0.5s"/>
Наши преимущества: {', '.join(user_data['advantages'][:3])}.
<break time="0.5s"/>
{user_data.get('call_to_action', 'Присоединяйтесь к нам и откройте новые возможности!')}
"""

    elif scenario == "employer":
        script = f"""
Компания {user_data['company_name']} приглашает к сотрудничеству!
<break time="0.5s"/>
Мы работаем в сфере {user_data['industry']}.
<break time="0.3s"/>
{user_data['description']}
<break time="0.5s"/>
Что мы предлагаем: {', '.join(user_data['benefits'][:3])}.
<break time="0.5s"/>
Станьте частью нашей команды!
"""

    else:
        raise ValueError(f"Unknown scenario: {scenario}")

    return script.strip()


def generate_video_business_card(user_data, scenario, output_dir="./output"):
    """
    Complete workflow: Generate a video business card from user data.

    Args:
        user_data: Dictionary with user information
        scenario: One of "university", "job_seeker", "employer"
        output_dir: Directory to save output files

    Returns:
        dict: Result with video_url and metadata, or None if failed
    """
    logger.info(f"Starting video generation for scenario: {scenario}")

    # Step 1: Validate environment
    if not validate_environment():
        return None

    # Step 2: Generate script from template
    logger.info("Step 1/5: Generating script from template...")
    try:
        script_text = generate_script_from_template(user_data, scenario)
        logger.info(f"Generated script ({len(script_text)} characters)")
        logger.debug(f"Script content:\n{script_text}")
    except Exception as e:
        logger.error(f"Failed to generate script: {e}")
        return None

    # Step 3: Generate audio with ElevenLabs
    logger.info("Step 2/5: Generating audio with ElevenLabs...")
    audio_title = f"{scenario}_{user_data.get('name', 'unnamed').replace(' ', '_')}"

    audio_path = generate_audio_with_elevenlabs(
        script_text=script_text,
        output_dir=output_dir,
        audio_title=audio_title,
        enable_audio_cutting=False  # Single avatar mode for simplicity
    )

    if not audio_path:
        logger.error("Audio generation failed")
        return None

    logger.info(f"✓ Audio generated successfully: {audio_path}")

    # Step 4: Upload audio to HeyGen
    logger.info("Step 3/5: Uploading audio to HeyGen...")
    api_key = os.environ.get("HEYGEN_API_KEY")
    avatar_id = os.environ.get("HEYGEN_AVATAR_ID_1")

    asset_id = upload_audio_file(api_key, audio_path)
    if not asset_id:
        logger.error("Audio upload to HeyGen failed")
        return None

    logger.info(f"✓ Audio uploaded successfully. Asset ID: {asset_id}")

    # Step 5: Generate video with HeyGen
    logger.info("Step 4/5: Generating video with HeyGen avatar...")
    video_id = generate_video_with_multiple_avatars(
        api_key=api_key,
        avatar_ids=[avatar_id],  # Single avatar
        audio_asset_ids=[asset_id]
    )

    if not video_id:
        logger.error("Video generation request failed")
        return None

    logger.info(f"✓ Video generation started. Video ID: {video_id}")

    # Step 6: Wait for video completion
    logger.info("Step 5/5: Waiting for video to be ready (this takes 5-15 minutes)...")
    logger.info("You can check status at: https://app.heygen.com/")

    video_url = check_video_status(api_key, video_id, max_wait_minutes=15)

    if not video_url:
        logger.error("Video generation timed out or failed")
        logger.info(f"Check video status manually with video_id: {video_id}")
        return None

    logger.info(f"✓ Video generation completed successfully!")

    # Return result
    result = {
        "success": True,
        "video_url": video_url,
        "video_id": video_id,
        "audio_path": audio_path,
        "scenario": scenario,
        "user_data": user_data
    }

    return result


def main():
    """Main function with example usage for all 3 scenarios."""

    # Example 1: Job Seeker
    logger.info("\n" + "="*60)
    logger.info("EXAMPLE 1: Job Seeker Video Business Card")
    logger.info("="*60 + "\n")

    job_seeker_data = {
        "name": "Иван Петров",
        "profession": "Python разработчик",
        "experience": "5 лет",
        "skills": ["Python", "Django", "PostgreSQL", "Docker", "REST API"],
        "additional_info": "Люблю решать сложные задачи и работать в команде!"
    }

    result = generate_video_business_card(
        user_data=job_seeker_data,
        scenario="job_seeker",
        output_dir="./output/job_seeker"
    )

    if result:
        logger.info(f"\n✓ SUCCESS! Video URL: {result['video_url']}")
        logger.info(f"  Video ID: {result['video_id']}")
        logger.info(f"  Audio saved to: {result['audio_path']}")
    else:
        logger.error("\n✗ FAILED to generate video")

    # Uncomment to test other scenarios:

    # # Example 2: University
    # logger.info("\n" + "="*60)
    # logger.info("EXAMPLE 2: University Presentation")
    # logger.info("="*60 + "\n")
    #
    # university_data = {
    #     "institution_name": "Московский технический университет",
    #     "description": "Мы готовим специалистов в области информационных технологий уже 50 лет.",
    #     "advantages": ["Современное оборудование", "Опытные преподаватели", "Трудоустройство выпускников"],
    #     "call_to_action": "Подайте заявку на нашем сайте уже сегодня!"
    # }
    #
    # result = generate_video_business_card(
    #     user_data=university_data,
    #     scenario="university",
    #     output_dir="./output/university"
    # )

    # # Example 3: Employer
    # logger.info("\n" + "="*60)
    # logger.info("EXAMPLE 3: Employer/Company Video")
    # logger.info("="*60 + "\n")
    #
    # employer_data = {
    #     "company_name": "ТехноИнновации",
    #     "industry": "искусственного интеллекта и машинного обучения",
    #     "description": "Мы создаём передовые решения для автоматизации бизнес-процессов.",
    #     "benefits": ["Конкурентная зарплата", "Удалённая работа", "Обучение и развитие", "Современный офис"]
    # }
    #
    # result = generate_video_business_card(
    #     user_data=employer_data,
    #     scenario="employer",
    #     output_dir="./output/employer"
    # )


if __name__ == "__main__":
    # Create output directories
    Path("./output/job_seeker").mkdir(parents=True, exist_ok=True)
    Path("./output/university").mkdir(parents=True, exist_ok=True)
    Path("./output/employer").mkdir(parents=True, exist_ok=True)

    # Run examples
    main()

    logger.info("\n" + "="*60)
    logger.info("Script execution completed")
    logger.info("="*60)
