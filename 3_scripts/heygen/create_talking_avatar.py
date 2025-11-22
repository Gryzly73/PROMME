import requests
import json
import time
import os

API_KEY = "NzYzODNmNTI5ODYyNGMyYTg1NzFhNTNmOWY4M2Q4OTYtMTc0MDczMjczOQ=="
BASE = "https://api.heygen.com"


# ---- 1. Upload asset ----
def upload_asset(file_path: str, content_type: str = None) -> dict:
    """Upload an asset (audio or image) to HeyGen."""
    # Use upload.heygen.com for asset uploads
    url = "https://upload.heygen.com/v1/asset"

    headers = {
        "X-Api-Key": API_KEY
    }
    
    # Determine content type if not provided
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
    print(f"Response: {resp.text}")

    resp.raise_for_status()
    result = resp.json()
    
    # HeyGen returns data.id, not data.asset_id
    if "data" in result and "id" in result["data"]:
        return {"asset_id": result["data"]["id"], "asset_url": result["data"].get("url", "")}
    else:
        raise ValueError(f"Unexpected response format: {result}")


# ---- 2. Wait for image processing and check for talking photo ----
def wait_for_talking_photo(image_asset_id: str, max_wait_seconds: int = 30, check_interval: int = 2) -> str:
    """Wait for HeyGen to process the image and create talking photo, then try to get it."""
    print(f"\n⏳ Ожидание обработки изображения (максимум {max_wait_seconds} секунд)...")
    
    headers = {
        "X-Api-Key": API_KEY
    }
    
    # Try to get talking photo by image_asset_id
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
        
        # Try GET requests to check if talking photo exists
        for endpoint in endpoints_to_check:
            try:
                resp = requests.get(endpoint, headers=headers, timeout=5)
                if resp.status_code == 200:
                    result = resp.json()
                    # Try to extract talking_photo_id from response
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


# ---- 3. Create talking photo from image asset ----
def create_talking_photo(image_asset_id: str) -> str:
    """Create a talking photo from an image asset."""
    # First, wait a bit and check if talking photo was auto-created
    talking_photo_id = wait_for_talking_photo(image_asset_id, max_wait_seconds=10)
    if talking_photo_id:
        return talking_photo_id
    
    # If not found, try to create it explicitly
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


# ---- 4. Generate video using image + audio ----
def generate_avatar_iv(image_asset_id: str, audio_asset_id: str) -> str:
    """Generate video with photo and audio using HeyGen API."""
    url = f"{BASE}/v2/video/generate"

    headers = {
        "X-Api-Key": API_KEY,
        "Content-Type": "application/json"
    }

    # Try to create talking photo first
    talking_photo_id = create_talking_photo(image_asset_id)
    if not talking_photo_id:
        talking_photo_id = image_asset_id  # Fallback to using image_asset_id directly

    # Try different formats to find what works
    formats_to_try = [
        # Format 1: Using talking_photo_id (flat structure) - with created talking photo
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
        # Format 2: Using image_asset_id directly in talking_photo structure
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
        # Format 3: Using photo_asset_id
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
        # Format 4: Standard avatar format (will fail if image_asset_id is not avatar_id)
        {
            "video_inputs": [{
                "character": {
                    "type": "avatar",
                    "avatar_id": image_asset_id,
                    "avatar_style": "normal",
                    "scale": 3.1,
                    "position": {"x": 0, "y": 0}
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
            "video_type": "vertical",
            "caption": True,
            "title": "Talking Photo Video"
        }
    ]

    last_error = None
    for i, payload in enumerate(formats_to_try, 1):
        char_type = payload['video_inputs'][0]['character']['type']
        print(f"\n🎬 Попытка {i}/{len(formats_to_try)}: type='{char_type}'...")
        resp = requests.post(url, headers=headers, json=payload)
        
        print(f"📊 Status: {resp.status_code}")
        response_text = resp.text[:300]  # Первые 300 символов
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
    
    # Если все форматы не сработали
    print("\n❌ Все форматы не сработали.")
    print("\n💡 Анализ ошибок:")
    print("   - API требует talking_photo_id (ID уже созданного talking photo)")
    print("   - image_asset_id - это просто загруженное изображение, не talking photo")
    print("\n💡 Возможные решения:")
    print("   1. Создайте talking photo через веб-интерфейс HeyGen")
    print("   2. Используйте уже созданный talking_photo_id вместо image_asset_id")
    print("   3. Проверьте, есть ли endpoint для создания talking photo из image_asset_id")
    print("   4. Создайте аватар через веб-интерфейс: https://www.heygen.com/app/avatar")
    
    if last_error:
        last_error.raise_for_status()  # Вызовет исключение с последней ошибкой
    return None


# ---- MAIN ----
if __name__ == "__main__":
    photo_path = "driver.jpg"
    audio_path = "audio_driver.mp3"
    
    # Try to load existing image_asset_id from file
    image_asset_id = None
    loaded_from_file = False
    try:
        with open("image_asset_id.txt", "r") as f:
            image_asset_id = f.read().strip()
            loaded_from_file = True
            print(f"📂 Загружен image_asset_id из файла: {image_asset_id}")
            print("   (Пропускаем загрузку изображения)")
    except FileNotFoundError:
        print("📂 Файл image_asset_id.txt не найден, загружаем новое изображение...")
    except Exception as e:
        print(f"⚠️  Ошибка при чтении файла: {e}, загружаем новое изображение...")
    
    # Upload photo if not loaded from file
    if not image_asset_id:
        print("\n🔄 Uploading photo...")
        photo_asset = upload_asset(photo_path)
        image_asset_id = photo_asset["asset_id"]

        print("\n🟦 image_asset_id =", image_asset_id)
        
        # Save image_asset_id to file for later use
        try:
            with open("image_asset_id.txt", "w") as f:
                f.write(image_asset_id)
            print("💾 image_asset_id сохранен в image_asset_id.txt")
        except Exception as e:
            print(f"⚠️  Не удалось сохранить image_asset_id: {e}")
    
    # Wait a bit for image processing (only if just uploaded)
    if not loaded_from_file:
        print("\n⏸️  Пауза 5 секунд для обработки изображения на сервере...")
        print("   (Это дает время HeyGen обработать изображение и создать talking photo)")
        time.sleep(5)
    else:
        print("\n⏸️  Используем существующий image_asset_id")
        print("   (Если нужно больше времени для обработки, увеличьте задержку в коде)")

    print("\n🔄 Uploading audio...")
    audio_asset = upload_asset(audio_path)
    audio_asset_id = audio_asset["asset_id"]

    print("\n🟦 audio_asset_id =", audio_asset_id)

    print("\n🎬 Generating video with photo and audio...")
    video_id = generate_avatar_iv(image_asset_id, audio_asset_id)

    if video_id:
        print("\n✅ DONE! video_id =", video_id)
    else:
        print("\n❌ Не удалось создать видео")
