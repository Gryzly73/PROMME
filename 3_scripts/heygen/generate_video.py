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


def check_video_status(video_id: str, max_wait_minutes: int = 15) -> dict:
    """Проверяет статус генерации видео и возвращает URL когда готово."""
    url = f"{BASE}/v1/video/{video_id}"
    headers = {"X-Api-Key": API_KEY}
    
    start_time = time.time()
    max_wait_seconds = max_wait_minutes * 60
    
    print(f"\n⏳ Ожидание готовности видео (максимум {max_wait_minutes} минут)...")
    
    while time.time() - start_time < max_wait_seconds:
        try:
            resp = requests.get(url, headers=headers, timeout=10)
            resp.raise_for_status()
            result = resp.json()
            
            status = result.get("data", {}).get("status") or result.get("status", "unknown")
            print(f"   Status: {status}")
            
            if status == "completed" or status == "done":
                video_url = (
                    result.get("data", {}).get("video_url") or
                    result.get("data", {}).get("url") or
                    result.get("video_url") or
                    result.get("url")
                )
                if video_url:
                    print(f"✅ Видео готово!")
                    return {"status": "done", "video_url": video_url, "data": result}
                else:
                    print(f"⚠️  Видео готово, но URL не найден в ответе")
                    return {"status": "done", "video_url": None, "data": result}
            elif status == "failed" or status == "error":
                print(f"❌ Генерация видео не удалась")
                return {"status": "failed", "video_url": None, "data": result}
            
            time.sleep(10)  # Проверяем каждые 10 секунд
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                print(f"⚠️  Видео еще не найдено, продолжаем ожидание...")
                time.sleep(10)
            else:
                print(f"⚠️  Ошибка при проверке статуса: {e}")
                time.sleep(10)
        except Exception as e:
            print(f"⚠️  Ошибка: {e}")
            time.sleep(10)
    
    print(f"⏱️  Превышено время ожидания ({max_wait_minutes} минут)")
    return {"status": "timeout", "video_url": None}


def download_video(video_url: str, output_path: str = None) -> str:
    """Скачивает видео по URL."""
    if output_path is None:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = f"video_heygen_{timestamp}.mp4"
    
    print(f"\n📥 Скачиваем видео...")
    print(f"   URL: {video_url[:80]}...")
    print(f"   Сохраняем в: {output_path}")
    
    try:
        resp = requests.get(video_url, stream=True, timeout=60)
        resp.raise_for_status()
        
        total_size = int(resp.headers.get('content-length', 0))
        downloaded = 0
        
        with open(output_path, 'wb') as f:
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        percent = (downloaded / total_size) * 100
                        print(f"\r   Прогресс: {percent:.1f}% ({downloaded}/{total_size} bytes)", end='', flush=True)
        
        print(f"\n✅ Видео скачано: {os.path.abspath(output_path)}")
        return output_path
        
    except Exception as e:
        print(f"\n❌ Ошибка при скачивании: {e}")
        raise


def generate_video(image_asset_id: str, audio_asset_id: str, background: str = "image", talking_photo_id: str = None) -> str:
    """Generate video with photo and audio using HeyGen API."""
    url = f"{BASE}/v2/video/generate"

    headers = {
        "X-Api-Key": API_KEY,
        "Content-Type": "application/json"
    }

    # Если talking_photo_id не передан, пробуем найти или создать
    if not talking_photo_id:
        # HeyGen может автоматически создать talking_photo при загрузке изображения
        # Подождем немного дольше
        print(f"⏳ Ожидание создания talking photo (может занять до 60 секунд)...")
        talking_photo_id = wait_for_talking_photo(image_asset_id, max_wait_seconds=60, check_interval=5)
        
        if not talking_photo_id:
            talking_photo_id = create_talking_photo(image_asset_id)
        
        if not talking_photo_id:
            print(f"⚠️  Talking photo не найден, пробуем использовать image_asset_id напрямую")
            talking_photo_id = image_asset_id
    else:
        print(f"✅ Используем переданный talking_photo_id: {talking_photo_id}")

    # Try different formats
    # Используем talking_photo_id если доступен, иначе image_asset_id
    formats_to_try = [
        {
            "video_inputs": [{
                "character": {
                    "type": "talking_photo",
                    "talking_photo_id": talking_photo_id if talking_photo_id else image_asset_id
                },
                "voice": {
                    "type": "audio",
                    "audio_asset_id": audio_asset_id
                },
                "background": {
                    "type": background,
                    "value": "#000000" if background == "color" else None
                } if background == "color" else {
                    "type": "image",
                    "image_asset_id": image_asset_id
                } if background == "image" else {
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
                    "type": background,
                    "value": "#000000" if background == "color" else None
                } if background == "color" else {
                    "type": "image",
                    "image_asset_id": image_asset_id
                } if background == "image" else {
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
                    "type": background,
                    "value": "#000000" if background == "color" else None
                } if background == "color" else {
                    "type": "image",
                    "image_asset_id": image_asset_id
                } if background == "image" else {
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
    parser.add_argument("--background", default="image", choices=["image", "color"], 
                        help="Тип фона: image (использовать фон из изображения), color (черный)")
    parser.add_argument("--wait-video", type=int, default=15, help="Время ожидания готовности видео (минуты)")
    parser.add_argument("--download", action="store_true", help="Автоматически скачать видео когда готово")
    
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
        if talking_photo_id:
            print(f"   talking_photo_id: {talking_photo_id}")
        else:
            print(f"   image_asset_id: {image_asset_id}")
        print(f"   audio_asset_id: {audio_asset_id}")
        print()
        
        video_id = generate_video(
            talking_photo_id or image_asset_id, 
            audio_asset_id, 
            background=args.background,
            talking_photo_id=talking_photo_id
        )
        
        if video_id:
            print("\n" + "="*70)
            print(f"✅ Генерация видео запущена! Video ID: {video_id}")
            print("="*70)
            
            # Ждем готовности видео, если запрошено
            if args.download:
                result = check_video_status(video_id, max_wait_minutes=args.wait_video)
                
                if result.get("status") == "done" and result.get("video_url"):
                    video_url = result["video_url"]
                    print(f"\n🎬 Video URL: {video_url}")
                    
                    # Скачиваем видео
                    try:
                        downloaded_path = download_video(video_url)
                        print("\n" + "="*70)
                        print(f"✅ ВИДЕО СОХРАНЕНО: {downloaded_path}")
                        print("="*70)
                    except Exception as e:
                        print(f"\n⚠️  Не удалось скачать видео: {e}")
                        print(f"💡 Скачайте вручную: {video_url}")
                else:
                    print(f"\n⚠️  Видео не готово или произошла ошибка")
                    print(f"   Status: {result.get('status')}")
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

