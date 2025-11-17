# PROMME Video Generation Scripts - Implementation Guide

This directory contains production-ready scripts extracted from the teleCreaaiQdrant video generation system, adapted for PROMME's video business card generation requirements.

## Project Overview

**Goal**: Create AI-powered video business cards for 3 user categories:
1. **Universities** - Educational institution presentations (30-45 sec)
2. **Job Seekers** - Personal video resumes (20-30 sec)
3. **Employers** - Company video business cards (30-45 sec)

**Key Requirements**:
- 15-60 second vertical videos (TikTok/Reels format)
- AI avatars with voice-over
- User input: Text + Photos
- Template-based generation
- Web interface (mobile + desktop)

---

## Directory Structure

```
3_scripts/
├── core/                          # Core video generation modules
│   ├── api_utils.py              # API retry logic & rate limiting
│   ├── generate_heygen_video.py  # HeyGen avatar video generation
│   ├── generate_audio.py         # ElevenLabs text-to-speech
│   ├── create_heygen_avatar.py   # Create custom avatars (optional)
│   ├── get_api_resources.py      # Fetch voices/avatars from APIs
│   └── audio_cutter.py           # Audio segmentation (optional)
├── config/                        # Configuration files
│   ├── .env.example              # Environment variables template
│   └── requirements.txt          # Python dependencies
├── setup_env.py                   # Interactive environment setup script
└── README.md                     # This file
```

---

## Quick Start

### 1. Setup Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r config/requirements.txt

# Install ffmpeg (required for audio processing)
# macOS:
brew install ffmpeg

# Ubuntu/Debian:
sudo apt-get install ffmpeg

# Windows:
# Download from https://ffmpeg.org/
```

### 2. Configure API Keys

**Option A: Automatic Setup (Recommended)**
```bash
# Run the interactive setup script
python setup_env.py

# This script will:
# 1. Prompt for API keys (or use existing ones from .env)
# 2. Automatically fetch available voices from ElevenLabs
# 3. Automatically fetch available avatars from HeyGen
# 4. Let you select which ones to use
# 5. Update .env file automatically
```

**Option B: Manual Setup**
```bash
# Copy environment template
cp config/.env.example config/.env

# Edit .env and add your API keys
nano config/.env  # or use your preferred editor
```

**Required API Keys**:
- **ElevenLabs** (Text-to-Speech): https://elevenlabs.io/
- **HeyGen** (Avatar Videos): https://www.heygen.com/

**Getting Voice IDs and Avatar IDs Automatically**:
You can use the utility script to fetch available resources:
```bash
# View all available voices and avatars
cd core
python get_api_resources.py

# Or use the setup script for interactive selection
cd ..
python setup_env.py
```

**Getting Your Custom Created Avatars**:
After creating avatars in your project, you can retrieve them via API:
```python
from core.get_api_resources import (
    get_heygen_avatars,
    get_custom_heygen_avatars,
    get_heygen_avatar_by_id,
    get_heygen_avatar_by_name
)
import os

api_key = os.environ.get("HEYGEN_API_KEY")

# Get only your custom created avatars
custom_avatars = get_custom_heygen_avatars(api_key)
for avatar in custom_avatars:
    print(f"Custom Avatar: {avatar['name']}, ID: {avatar['avatar_id']}")

# Get all avatars (including pre-built and custom)
all_avatars = get_heygen_avatars(api_key)

# Get specific avatar by ID
avatar_info = get_heygen_avatar_by_id(api_key, "your_avatar_id_here")

# Get avatar by name
avatar_info = get_heygen_avatar_by_name(api_key, "My Avatar")
```

### 3. Test the Scripts

```bash
# Test audio generation
cd core
python generate_audio.py

# Test video generation (after generating audio)
python generate_heygen_video.py
```

---

## Core Modules Overview

### 1. `api_utils.py` - API Utilities

**Purpose**: Provides robust error handling, retry logic, and rate limiting for API calls.

**Key Features**:
- Exponential backoff retry decorator
- Rate limiting to avoid API throttling
- Handles 429 (rate limit) and 529 (overload) errors automatically

**Usage Example**:
```python
from core.api_utils import exponential_backoff_retry, RateLimiter

@exponential_backoff_retry(max_retries=5)
def my_api_call():
    # Your API call here
    response = requests.post(url, json=data)
    return response.json()

# Rate limiting
rate_limiter = RateLimiter(calls_per_minute=10)
with rate_limiter:
    result = my_api_call()
```

---

### 2. `generate_audio.py` - Text-to-Speech Generation

**Purpose**: Converts text to natural-sounding speech using ElevenLabs API.

**Key Features**:
- Supports SSML tags (e.g., `<break time="0.5s"/>` for pauses)
- Multilingual support (Russian recommended for PROMME)
- Optional audio cutting for multi-avatar videos
- Configurable voice settings (stability, similarity)

**Usage Example**:
```python
from core.generate_audio import generate_audio_with_elevenlabs

# Simple audio generation
script_text = """
Здравствуйте! Меня зовут Иван, и я ищу работу в сфере IT.
<break time="0.5s"/>
Имею 5 лет опыта в разработке на Python и JavaScript.
"""

audio_path = generate_audio_with_elevenlabs(
    script_text=script_text,
    output_dir="./output",
    audio_title="job_seeker_ivan",
    enable_audio_cutting=False  # Set to True for multi-avatar videos
)

if audio_path:
    print(f"Audio generated: {audio_path}")
```

**PROMME Integration Notes**:
- Use Russian voices from ElevenLabs library
- Adjust `stability` (0.3-0.7) for different tones:
  - Lower = more expressive
  - Higher = more consistent
- Test different voices for each user category (formal for universities, energetic for job seekers, professional for employers)

---

### 3. `generate_heygen_video.py` - Avatar Video Generation

**Purpose**: Creates avatar videos using HeyGen API with uploaded audio.

**Key Features**:
- Uploads audio to HeyGen
- Generates videos with AI avatars
- Supports multiple avatars/camera angles
- Vertical video format (720x1280, 9:16 aspect ratio)
- Auto-generated subtitles/captions
- Production mode (no watermarks)

**Usage Example**:
```python
from core.generate_heygen_video import (
    upload_audio_file,
    generate_video_with_multiple_avatars,
    check_video_status
)
import os

# Configuration
api_key = os.environ.get("HEYGEN_API_KEY")
avatar_1_id = os.environ.get("HEYGEN_AVATAR_ID_1")
avatar_2_id = os.environ.get("HEYGEN_AVATAR_ID_2")

# Single avatar workflow (simpler)
audio_path = "./output/audio.mp3"
asset_id = upload_audio_file(api_key, audio_path)

video_id = generate_video_with_multiple_avatars(
    api_key=api_key,
    avatar_ids=[avatar_1_id],  # Single avatar
    audio_asset_ids=[asset_id]
)

# Wait for video to be ready (takes 5-15 minutes)
video_url = check_video_status(api_key, video_id, max_wait_minutes=15)
print(f"Video ready: {video_url}")
```

**Multi-Avatar Workflow** (Advanced):
```python
# Requires audio cutting first
from core.audio_cutter import cut_audio_file

# Cut audio into 4 parts
parts = cut_audio_file(
    input_file=audio_path,
    output_dir="./output/parts",
    num_desired_cuts=3  # Results in 4 parts
)

# Upload all parts
asset_ids = [upload_audio_file(api_key, part) for part in parts]

# Generate video with alternating avatars
avatar_ids = [avatar_1_id, avatar_2_id, avatar_1_id, avatar_2_id]
video_id = generate_video_with_multiple_avatars(api_key, avatar_ids, asset_ids)
```

**PROMME Integration Notes**:
- Choose appropriate avatars for each category:
  - University: Professional, formal appearance
  - Job Seeker: Friendly, approachable
  - Employer: Corporate, authoritative
- Test with single avatar first (simpler)
- Multi-avatar adds dynamism but increases complexity

**Creating Custom Avatars**:
You can create custom avatars in your project using the `create_heygen_avatar.py` module:
- **Instant Avatar** (from video): Requires 2-minute video of person speaking
- **Photo Avatar** (from image): Simpler avatar created from a photo
- See `core/create_heygen_avatar.py` for details

---

### 4. `create_heygen_avatar.py` - Avatar Creation (Optional)

**Purpose**: Create custom avatars in HeyGen from videos or photos via API.

**Key Features**:
- Create Instant Avatar from video (2-minute video required)
- Create avatar from photo/image
- Check avatar creation status
- Useful for personalized video business cards

**Usage Example**:
```python
from core.create_heygen_avatar import (
    create_instant_avatar_from_video,
    create_avatar_from_photo,
    check_avatar_status
)
import os

api_key = os.environ.get("HEYGEN_API_KEY")

# Create Instant Avatar from video
avatar_id = create_instant_avatar_from_video(
    api_key=api_key,
    video_path="./user_video.mp4",
    avatar_name="User Avatar",
    gender="neutral"
)

# Or create from photo
avatar_id = create_avatar_from_photo(
    api_key=api_key,
    photo_path="./user_photo.jpg",
    avatar_name="Photo Avatar"
)

if avatar_id:
    print(f"Avatar created! ID: {avatar_id}")
    # Use this avatar_id in generate_heygen_video.py
```

**Command-line Usage**:
```bash
# Create from video
python core/create_heygen_avatar.py video ./my_video.mp4 "My Avatar"

# Create from photo
python core/create_heygen_avatar.py photo ./my_photo.jpg "Photo Avatar"
```

**PROMME Integration Notes**:
- Users can upload their own photos/videos to create personalized avatars
- Instant Avatar (from video) provides more realistic results
- Photo Avatar is faster but less realistic
- Avatar creation may take several minutes to process
- Created avatars can be reused for multiple video generations

**Retrieving Created Avatars**:
After creating avatars, retrieve them via API:
```python
from core.get_api_resources import get_custom_heygen_avatars, get_heygen_avatar_by_id

# Get all avatars you created
my_avatars = get_custom_heygen_avatars(api_key)
# Returns: [{"avatar_id": "...", "name": "...", ...}, ...]

# Get specific avatar by ID
avatar_info = get_heygen_avatar_by_id(api_key, "your_avatar_id")
```

---

### 5. `audio_cutter.py` - Audio Segmentation (Optional)

**Purpose**: Cuts audio into multiple parts based on silence detection for dynamic multi-avatar videos.

**When to Use**:
- ✅ Use if you want multiple camera angles/avatars in one video
- ✅ Use for longer videos (45+ seconds) to add visual variety
- ❌ Skip for MVP - single avatar is simpler and faster

**Usage Example**:
```python
from core.audio_cutter import cut_audio_file

parts = cut_audio_file(
    input_file="./output/audio.mp3",
    output_dir="./output/parts",
    min_silence_len_param=2200,  # Minimum silence: 2.2 seconds
    min_target_silence_duration=2.2,
    max_target_silence_duration=10.0,
    num_desired_cuts=3,  # Creates 4 parts
    end_of_word_buffer_ms=500  # Buffer to avoid cutting words
)

# Returns: ["./output/parts/part_1.mp3", "part_2.mp3", ...]
```

---

## Complete Workflow Example

Here's a complete example of generating a video business card:

```python
import os
from dotenv import load_dotenv
from core.generate_audio import generate_audio_with_elevenlabs
from core.generate_heygen_video import (
    upload_audio_file,
    generate_video_with_multiple_avatars,
    check_video_status
)

# Load environment variables
load_dotenv("config/.env")

# Step 1: Define user input (from web form)
user_data = {
    "name": "Иван Петров",
    "category": "job_seeker",
    "profession": "Python разработчик",
    "skills": ["Python", "Django", "PostgreSQL"],
    "experience": "5 лет",
}

# Step 2: Generate script from template
script_text = f"""
Здравствуйте! Меня зовут {user_data['name']}.
<break time="0.5s"/>
Я {user_data['profession']} с опытом работы {user_data['experience']}.
<break time="0.3s"/>
Мои ключевые навыки: {', '.join(user_data['skills'])}.
<break time="0.5s"/>
Готов к новым вызовам и интересным проектам!
"""

# Step 3: Generate audio
audio_path = generate_audio_with_elevenlabs(
    script_text=script_text,
    output_dir="./output",
    audio_title=f"job_seeker_{user_data['name'].replace(' ', '_')}",
    enable_audio_cutting=False
)

if not audio_path:
    print("Audio generation failed")
    exit(1)

# Step 4: Upload audio to HeyGen
api_key = os.environ.get("HEYGEN_API_KEY")
avatar_id = os.environ.get("HEYGEN_AVATAR_ID_1")

asset_id = upload_audio_file(api_key, audio_path)
if not asset_id:
    print("Audio upload failed")
    exit(1)

# Step 5: Generate video
video_id = generate_video_with_multiple_avatars(
    api_key=api_key,
    avatar_ids=[avatar_id],
    audio_asset_ids=[asset_id]
)

if not video_id:
    print("Video generation failed")
    exit(1)

# Step 6: Wait for video completion
print("Waiting for video to be generated (this takes 5-15 minutes)...")
video_url = check_video_status(api_key, video_id, max_wait_minutes=15)

if video_url:
    print(f"✓ Success! Video URL: {video_url}")
    # Save video URL to database or return to user
else:
    print("✗ Video generation timed out or failed")
```

---

## Integration with PROMME Web Interface

### Architecture Recommendation

```
PROMME System Architecture:

┌─────────────────────────────────────────┐
│         Web Interface (Frontend)        │
│  (React/Vue/HTML + JavaScript)          │
│  - User forms (3 scenarios)             │
│  - Photo upload                         │
│  - Preview & download                   │
└─────────────────┬───────────────────────┘
                  │ HTTP API
┌─────────────────▼───────────────────────┐
│     Backend API (FastAPI/Flask)         │
│  - Request validation                   │
│  - Template rendering                   │
│  - Job queue management                 │
└─────────────────┬───────────────────────┘
                  │ Function calls
┌─────────────────▼───────────────────────┐
│      Core Video Generation Scripts      │
│  - generate_audio.py                    │
│  - generate_heygen_video.py             │
│  - api_utils.py                         │
└─────────────────────────────────────────┘
```

### FastAPI Example Endpoint

```python
from fastapi import FastAPI, UploadFile, File, Form
from pydantic import BaseModel
from typing import List
import uuid

app = FastAPI()

class VideoRequest(BaseModel):
    category: str  # "university", "job_seeker", "employer"
    name: str
    description: str
    skills: List[str] = []
    # ... other fields

@app.post("/generate-video")
async def generate_video(
    request: VideoRequest,
    photos: List[UploadFile] = File(...)
):
    # 1. Validate input
    # 2. Save photos temporarily
    # 3. Generate script from template
    # 4. Call generate_audio_with_elevenlabs()
    # 5. Call HeyGen API
    # 6. Return job ID to user

    job_id = str(uuid.uuid4())

    # Start async task (use Celery, RQ, or background tasks)
    # background_tasks.add_task(process_video, job_id, request)

    return {"job_id": job_id, "status": "processing"}

@app.get("/video-status/{job_id}")
async def get_video_status(job_id: str):
    # Check status from database
    # Return: {"status": "completed", "video_url": "..."}
    pass
```

---

## Templates System

You need to create **3 scenario templates** in `../4_templates/`:

### Template Structure

```python
# templates/job_seeker_template.py

def generate_job_seeker_script(user_data):
    """
    Generate script for job seeker video business card.

    Args:
        user_data: dict with keys: name, profession, skills, experience

    Returns:
        str: Script text with SSML tags
    """
    script = f"""
    Здравствуйте! Меня зовут {user_data['name']}.
    <break time="0.5s"/>
    Я {user_data['profession']} с опытом работы {user_data['experience']}.
    <break time="0.3s"/>
    Мои ключевые навыки: {', '.join(user_data['skills'][:3])}.
    <break time="0.5s"/>
    {user_data.get('additional_info', 'Готов к новым вызовам!')}
    <break time="0.3s"/>
    Свяжитесь со мной для обсуждения возможностей сотрудничества.
    """
    return script.strip()
```

**Create 3 templates**:
1. `university_template.py` - 30-45 sec scripts
2. `job_seeker_template.py` - 20-30 sec scripts
3. `employer_template.py` - 30-45 sec scripts

---

## What You Still Need to Build

### 1. Web Interface ⚠️ HIGH PRIORITY
- Frontend form for 3 scenarios
- Photo upload functionality
- Video preview/download page
- Responsive design (mobile + desktop)

**Recommended Stack**:
- Frontend: React/Vue.js or simple HTML + Tailwind CSS
- Backend: FastAPI (Python) or Flask
- Database: SQLite (for MVP) or PostgreSQL

### 2. Template System
- 3 scenario-specific templates
- Dynamic text generation based on user input
- Character limits (for 15-60 sec videos)

### 3. Photo Integration
- Photo upload and validation
- Photo processing (resize, format conversion)
- Integration with HeyGen background or overlay

### 4. User Flow Management
- Request tracking (job queue)
- Status updates (processing, completed, failed)
- Video storage and delivery

### 5. Error Handling
- API failure fallbacks
- User-friendly error messages
- Retry mechanisms

---

## API Cost Estimates

| Service | Free Tier | Paid Pricing | Est. Cost per Video |
|---------|-----------|--------------|---------------------|
| **ElevenLabs** | 10,000 chars/month | $5/month (30k chars) | ~$0.02-0.05 |
| **HeyGen** | Limited trial | $24/month (15 credits) | ~$1.60 per credit |
| **Total** | - | - | **~$1.60-1.65 per video** |

**Budget Recommendations**:
- MVP testing: Use free tiers
- Demo: Estimate 50-100 videos = $80-165
- Production: Monitor usage, set limits

---

## Testing Checklist

- [ ] Test ElevenLabs API with Russian voice
- [ ] Test HeyGen API with single avatar
- [ ] Generate sample video for each scenario
- [ ] Test error handling (invalid API keys, timeouts)
- [ ] Test with different text lengths (20s, 30s, 45s, 60s)
- [ ] Verify video format (720x1280, vertical)
- [ ] Check subtitle/caption quality
- [ ] Test on mobile devices

---

## Troubleshooting

### Issue: "ELEVENLABS_API_KEY not found"
**Solution**: Make sure `.env` file exists in `config/` and contains valid API key.

### Issue: "ffmpeg not found"
**Solution**: Install ffmpeg:
```bash
# macOS
brew install ffmpeg

# Ubuntu
sudo apt-get install ffmpeg
```

### Issue: "HeyGen video generation times out"
**Solution**:
- Videos take 5-15 minutes to generate
- Increase `max_wait_minutes` parameter
- Check HeyGen dashboard for errors

### Issue: "Audio cutting fails"
**Solution**:
- Use single avatar mode (simpler)
- Adjust silence detection parameters
- Ensure audio has natural pauses (2-10 seconds)

---

## Next Steps for Maksim

1. **Setup Environment** (30 min)
   - Install dependencies
   - Configure API keys
   - Test scripts

2. **Build Templates** (2-3 hours)
   - Create 3 scenario templates
   - Test with sample data
   - Validate output quality

3. **Design Web Interface** (1-2 days)
   - Sketch UI/UX
   - Build frontend forms
   - Implement photo upload

4. **Build Backend API** (2-3 days)
   - FastAPI setup
   - Integrate core scripts
   - Add job queue (async processing)

5. **Integration & Testing** (2-3 days)
   - Connect frontend ↔ backend ↔ core scripts
   - End-to-end testing
   - Fix bugs

6. **Demo Preparation** (1 day)
   - Generate sample videos
   - Prepare presentation
   - Deploy to test environment

**Total Estimated Time**: 7-10 days for working MVP

---

## Additional Resources

- **Original Workflow**: See `../5_reference_docs/original_workflow_README.md`
- **ElevenLabs API Docs**: https://docs.elevenlabs.io/
- **HeyGen API Docs**: https://docs.heygen.com/
- **FastAPI Tutorial**: https://fastapi.tiangolo.com/tutorial/
- **pydub Documentation**: http://pydub.com/

---

## Questions?

If you have questions about these scripts or need clarification:
1. Review the original workflow in `../5_reference_docs/`
2. Check API documentation for specific services
3. Test scripts with simple examples first
4. Ask Darkhan for clarification on architecture decisions

---

**Good luck with PROMME, Maksim! 🚀**

---

## Git Repository Setup

To initialize Git for this project:

1. **Quick Setup** (Windows):
   ```bash
   init_git.bat
   ```

2. **Quick Setup** (Linux/Mac):
   ```bash
   chmod +x init_git.sh
   ./init_git.sh
   ```

3. **Manual Setup**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit: PROMME project"
   ```

**Important**: See `../GIT_SETUP.md` (English) or `../GIT_SETUP_RU.md` (Russian) for detailed instructions.

**Security**: Never commit `.env` files or `креды.txt` - they are automatically ignored via `.gitignore`.

---

_Last updated: November 13, 2025_
_Prepared by: AI Assistant for Darkhan_
