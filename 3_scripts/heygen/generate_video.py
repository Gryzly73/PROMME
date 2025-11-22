"""
Скрипт для генерации видео в HeyGen используя сохраненный image_asset_id.

Использование:
    python generate_video.py audio.mp3
    
Или с указанием image_asset_id:
    python generate_video.py audio.mp3 --image-id <image_asset_id>

Скрипт автоматически загрузит image_asset_id из image_asset_id.txt,
если файл существует.
"""

import requests
import json
import time
import sys
import os
import argparse

API_KEY = "NzYzODNmNTI5ODYyNGMyYTg1NzFhNTNmOWY4M2Q4OTYtMTc0MDczMjczOQ=="
BASE = "https://api.heygen.com"


def upload_asset(file_path: str, content_type: str = None) -> dict:
    """Upload an asset (audio or image) to HeyGen."""
    url = "https://upload.heygen.com/v1/asset"

    headers = {
        "X-Api-Key": API_KEY
    }
    
    if content_type is None:
        if file_path.lower().endswith(('.mp3', '.wav', '.m4a', '.ogg')):
            content_type = "audio/mpeg"
        elif file_path.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
            content_type = "image/jpeg"
        else:
            content_type = "application/octet-stream"
    
    headers["Content-Type"] = content_type

    print(f"📤 Uploading {file_path}...")
    with open(file_path, "rb") as file:
        resp = requests.post(url, headers=headers, data=file)

    print(f"📊 Upload status: {resp.status_code}")
    
    resp.raise_for_status()
    result = resp.json()
    
    if "data" in result and "id" in result["data"]:
        return {"asset_id": result["data"]["id"], "asset_url": result["data"].get("url", "")}
    else:
        raise ValueError(f"Unexpected response format: {result}")


def wait_for_talking_photo(image_asset_id: str, max_wait_seconds: int = 30, check_interval: int = 2) -> str:
    """Wait for HeyGen to process the image and create talking photo."""
    print(f"\n⏳ Ожидание обработки изображения (максимум {max_wait_seconds} секунд)...")
    
    headers = {
        "X-Api-Key": API_KEY
    }
    
    endpoints_to_check = [
        f"{BASE}/v1/talking_photo?image_asset_id={image_asset_id}",
        f"{BASE}/v2/talking_photo?image_asset_id={image_asset_id}",
        f"{BASE}/v1/talking_photo/{image_asset_id}",
        f"{BASE}/v2/talking_photo/{image_asset_id}",
        f"{BASE}/v1/talking_photos?asset_id={image_asset_id}",
        f"{BASE}/v2/talking_photos?asset_id={image_asset_id}",
    ]
    
    start_time = time.time()
    attempt = 0
    
    while time.time() - start_time < max_wait_seconds:
        attempt += 1
        elapsed = int(time.time() - start_time)
        print(f"   Попытка {attempt} ({elapsed}/{max_wait_seconds} сек)...", end=" ")
        
        for endpoint in endpoints_to_check:
            try:
                resp = requests.get(endpoint, headers=headers, timeout=5)
                if resp.status_code == 200:
                    result = resp.json()
                    talking_photo_id = (
                        result.get("data", {}).get("talking_photo_id") or
                        result.get("data", {}).get("id") or
                        result.get("talking_photo_id") or
                        result.get("id")
                    )
                    if talking_photo_id:
                        print(f"✅ Найден talking photo! ID: {talking_photo_id}")
                        return talking_photo_id
            except:
                continue
        
        print("не найден")
        time.sleep(check_interval)
    
    print(f"\n⚠️  Talking photo не найден после {max_wait_seconds} секунд ожидания")
    return None


def create_talking_photo(image_asset_id: str) -> str:
    """Create a talking photo from an image asset."""
    talking_photo_id = wait_for_talking_photo(image_asset_id, max_wait_seconds=10)
    if talking_photo_id:
        return talking_photo_id
    
    print("\n🔍 Пробуем создать talking photo явно...")
    endpoints_to_try = [
        f"{BASE}/v1/talking_photo/create",
        f"{BASE}/v2/talking_photo/create",
        f"{BASE}/v1/talking_photo",
        f"{BASE}/v2/talking_photo",
    ]
    
    headers = {
        "X-Api-Key": API_KEY,
        "Content-Type": "application/json"
    }
    
    payloads_to_try = [
        {"image_asset_id": image_asset_id},
        {"photo_asset_id": image_asset_id},
        {"asset_id": image_asset_id},
        {"image_id": image_asset_id},
    ]
    
    for endpoint in endpoints_to_try:
        for payload in payloads_to_try:
            try:
                print(f"   Пробуем: {endpoint}")
                resp = requests.post(endpoint, headers=headers, json=payload, timeout=10)
                if resp.status_code == 200:
                    result = resp.json()
                    talking_photo_id = result.get("data", {}).get("talking_photo_id") or result.get("data", {}).get("id")
                    if talking_photo_id:
                        print(f"✅ Talking photo создан! ID: {talking_photo_id}")
                        return talking_photo_id
            except Exception as e:
                continue
    
    print("⚠️  Не удалось создать talking photo через API")
    return None


def generate_video(image_asset_id: str, audio_asset_id: str) -> str:
    """Generate video with photo and audio using HeyGen API."""
    url = f"{BASE}/v2/video/generate"

    headers = {
        "X-Api-Key": API_KEY,
        "Content-Type": "application/json"
    }

    # Try to create talking photo first
    talking_photo_id = create_talking_photo(image_asset_id)
    if not talking_photo_id:
        talking_photo_id = image_asset_id

    # Try different formats
    formats_to_try = [
        {
            "video_inputs": [{
                "character": {
                    "type": "talking_photo",
                    "talking_photo_id": talking_photo_id
                },
                "voice": {
                    "type": "audio",
                    "audio_asset_id": audio_asset_id
                },
                "background": {
                    "type": "color",
                    "value": "#000000"
                }
            }],
            "test": False,
            "dimension": {"width": 720, "height": 1280},
            "video_type": "vertical"
        },
        {
            "video_inputs": [{
                "character": {
                    "type": "talking_photo",
                    "image_asset_id": image_asset_id
                },
                "voice": {
                    "type": "audio",
                    "audio_asset_id": audio_asset_id
                },
                "background": {
                    "type": "color",
                    "value": "#000000"
                }
            }],
            "test": False,
            "dimension": {"width": 720, "height": 1280},
            "video_type": "vertical"
        },
        {
            "video_inputs": [{
                "character": {
                    "type": "talking_photo",
                    "photo_asset_id": image_asset_id
                },
                "voice": {
                    "type": "audio",
                    "audio_asset_id": audio_asset_id
                },
                "background": {
                    "type": "color",
                    "value": "#000000"
                }
            }],
            "test": False,
            "dimension": {"width": 720, "height": 1280},
            "video_type": "vertical"
        },
    ]

    last_error = None
    for i, payload in enumerate(formats_to_try, 1):
        char_type = payload['video_inputs'][0]['character']['type']
        print(f"\n🎬 Попытка {i}/{len(formats_to_try)}: type='{char_type}'...")
        resp = requests.post(url, headers=headers, json=payload)
        
        print(f"📊 Status: {resp.status_code}")
        response_text = resp.text[:300]
        print(f"Response: {response_text}...")
        
        if resp.status_code == 200:
            result = resp.json()
            video_id = result.get("data", {}).get("video_id")
            if video_id:
                print(f"✅ Успешно! Video ID: {video_id}")
                return video_id
        
        last_error = resp
        if i < len(formats_to_try):
            print("⚠️  Не сработало, пробуем следующий формат...")
    
    print("\n❌ Все форматы не сработали.")
    print("\n💡 Возможные решения:")
    print("   1. Убедитесь, что image_asset_id корректен")
    print("   2. Попробуйте загрузить изображение заново через upload_photo.py")
    print("   3. Создайте talking photo через веб-интерфейс HeyGen")
    
    if last_error:
        last_error.raise_for_status()
    return None


def main():
    parser = argparse.ArgumentParser(
        description="Генерация видео в HeyGen используя сохраненный image_asset_id",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  python generate_video.py audio.mp3
  python generate_video.py audio.mp3 --image-id <image_asset_id>
  python generate_video.py audio.mp3 --wait-time 60
        """
    )
    
    parser.add_argument("audio_path", help="Путь к аудио файлу")
    parser.add_argument("--image-id", help="image_asset_id (если не указан, загружается из image_asset_id.txt)")
    parser.add_argument("--wait-time", type=int, default=30, help="Время ожидания обработки изображения (секунды)")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.audio_path):
        print(f"❌ Ошибка: Файл не найден: {args.audio_path}")
        sys.exit(1)
    
    print("="*70)
    print("ГЕНЕРАЦИЯ ВИДЕО В HEYGEN")
    print("="*70)
    print()
    
    # Load image_asset_id
    image_asset_id = None
    
    if args.image_id:
        image_asset_id = args.image_id
        print(f"📋 Используем указанный image_asset_id: {image_asset_id}")
    else:
        try:
            with open("image_asset_id.txt", "r") as f:
                image_asset_id = f.read().strip()
                print(f"📂 Загружен image_asset_id из файла: {image_asset_id}")
        except FileNotFoundError:
            print("❌ Ошибка: Файл image_asset_id.txt не найден")
            print("\n💡 Решения:")
            print("   1. Сначала запустите: python upload_photo.py photo.jpg")
            print("   2. Или укажите --image-id <image_asset_id>")
            sys.exit(1)
        except Exception as e:
            print(f"❌ Ошибка при чтении файла: {e}")
            sys.exit(1)
    
    if not image_asset_id:
        print("❌ Ошибка: image_asset_id не найден")
        sys.exit(1)
    
    try:
        # Upload audio
        print(f"\n🔄 Uploading audio: {args.audio_path}")
        audio_asset = upload_asset(args.audio_path)
        audio_asset_id = audio_asset["asset_id"]
        print(f"✅ Аудио загружено! audio_asset_id = {audio_asset_id}")
        
        # Generate video
        print(f"\n🎬 Generating video...")
        print(f"   image_asset_id: {image_asset_id}")
        print(f"   audio_asset_id: {audio_asset_id}")
        print()
        
        video_id = generate_video(image_asset_id, audio_asset_id)
        
        if video_id:
            print("\n" + "="*70)
            print(f"✅ ГОТОВО! Video ID: {video_id}")
            print("="*70)
        else:
            print("\n" + "="*70)
            print("❌ Не удалось создать видео")
            print("="*70)
            sys.exit(1)
            
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

