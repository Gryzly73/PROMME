"""
Генерация видео через Hedra AI
Альтернатива D-ID и HeyGen для прямой генерации из фото и аудио.

Hedra предлагает:
- Многоязычную синхронизацию губ
- Контролируемое моргание глаз
- Динамическое управление мимикой
- Видео до 60 секунд

ВАЖНО: Нужно проверить наличие и документацию API на https://www.hedra-ai.com
Этот скрипт - шаблон, который нужно адаптировать под реальный API Hedra.

Требования:
1. Зарегистрируйтесь на https://www.hedra-ai.com
2. Получите API ключ (если доступен)
3. Установите переменную окружения: HEDRA_API_KEY=your_key
   Или укажите ключ в файле config/.env
"""

import requests
import json
import sys
import os
import time
from pathlib import Path

# Попытка загрузить API ключ из .env файла
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / "config" / ".env"
    load_dotenv(env_path)
except:
    pass

HEDRA_API_KEY = os.environ.get("HEDRA_API_KEY")
# ВАЖНО: Проверьте актуальный базовый URL API на сайте Hedra
HEDRA_BASE = os.environ.get("HEDRA_API_BASE", "https://api.hedra-ai.com")


def upload_file_to_hedra(file_path: str, api_key: str) -> str:
    """Загружает файл (фото или аудио) в Hedra и возвращает URL или ID."""
    # ВАЖНО: Адаптируйте под реальный API Hedra
    # Это примерная структура, нужно проверить документацию
    
    url = f"{HEDRA_BASE}/upload"  # Проверьте правильный endpoint
    
    headers = {
        "Authorization": f"Bearer {api_key}"  # Проверьте формат авторизации
    }
    
    print(f"📤 Uploading {file_path} to Hedra...")
    with open(file_path, "rb") as file:
        files = {"file": (os.path.basename(file_path), file)}
        resp = requests.post(url, headers=headers, files=files, timeout=30)
    
    resp.raise_for_status()
    result = resp.json()
    
    # Адаптируйте под формат ответа Hedra API
    if "url" in result:
        return result["url"]
    elif "id" in result:
        return result["id"]
    elif "file_id" in result:
        return result["file_id"]
    else:
        raise ValueError(f"Unexpected response: {result}")


def generate_video_hedra(photo_url_or_id: str, audio_url_or_id: str, api_key: str) -> dict:
    """Генерирует видео через Hedra API из фото и аудио."""
    # ВАЖНО: Адаптируйте под реальный API Hedra
    # Это примерная структура, нужно проверить документацию
    
    url = f"{HEDRA_BASE}/generate"  # Проверьте правильный endpoint
    
    headers = {
        "Authorization": f"Bearer {api_key}",  # Проверьте формат авторизации
        "Content-Type": "application/json"
    }
    
    # Примерная структура payload - адаптируйте под Hedra API
    payload = {
        "image_url": photo_url_or_id,  # Или "image_id" в зависимости от API
        "audio_url": audio_url_or_id,   # Или "audio_id"
        # Возможные дополнительные параметры Hedra:
        # "language": "ru",  # Для многоязычной синхронизации
        # "blink_control": True,  # Контроль моргания
        # "facial_expression": "natural"  # Управление мимикой
    }
    
    print(f"🎬 Generating video with Hedra...")
    print(f"   Photo: {photo_url_or_id[:50]}...")
    print(f"   Audio: {audio_url_or_id[:50]}...")
    
    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    resp.raise_for_status()
    
    return resp.json()


def check_video_status(job_id: str, api_key: str, max_wait_minutes: int = 10) -> dict:
    """Проверяет статус генерации видео."""
    # ВАЖНО: Адаптируйте под реальный API Hedra
    url = f"{HEDRA_BASE}/status/{job_id}"  # Проверьте правильный endpoint
    headers = {"Authorization": f"Bearer {api_key}"}
    
    start_time = time.time()
    max_wait_seconds = max_wait_minutes * 60
    
    print(f"\n⏳ Waiting for video generation (max {max_wait_minutes} minutes)...")
    
    while time.time() - start_time < max_wait_seconds:
        resp = requests.get(url, headers=headers, timeout=10)
        resp.raise_for_status()
        result = resp.json()
        
        status = result.get("status", "unknown")
        print(f"   Status: {status}")
        
        if status == "completed" or status == "done":
            print(f"✅ Video ready!")
            return result
        elif status == "error" or status == "failed":
            print(f"❌ Generation failed")
            return result
        
        time.sleep(5)
    
    print(f"⏱️  Timeout after {max_wait_minutes} minutes")
    return None


def main():
    if not HEDRA_API_KEY:
        print("❌ Ошибка: HEDRA_API_KEY не найден")
        print("\n💡 Решения:")
        print("   1. Установите переменную окружения: HEDRA_API_KEY=your_key")
        print("   2. Добавьте в config/.env: HEDRA_API_KEY=your_key")
        print("   3. Получите API ключ на https://www.hedra-ai.com")
        print("\n⚠️  ВАЖНО: Проверьте наличие API на сайте Hedra!")
        print("   Этот скрипт - шаблон, который нужно адаптировать")
        print("   под реальную документацию API Hedra.")
        sys.exit(1)
    
    if len(sys.argv) < 3:
        print("❌ Ошибка: Укажите путь к фото и аудио файлам")
        print("\nИспользование:")
        print("  python hedra_generate.py <photo.jpg> <audio.mp3>")
        print("\nПример:")
        print("  python hedra_generate.py driver.jpg audio_driver.mp3")
        sys.exit(1)
    
    photo_path = sys.argv[1]
    audio_path = sys.argv[2]
    
    if not os.path.exists(photo_path):
        print(f"❌ Файл не найден: {photo_path}")
        sys.exit(1)
    
    if not os.path.exists(audio_path):
        print(f"❌ Файл не найден: {audio_path}")
        sys.exit(1)
    
    print("=" * 70)
    print("ГЕНЕРАЦИЯ ВИДЕО ЧЕРЕЗ HEDRA AI")
    print("=" * 70)
    print()
    print("⚠️  ВНИМАНИЕ: Этот скрипт требует адаптации под реальный API Hedra!")
    print("   Проверьте документацию на https://www.hedra-ai.com")
    print()
    
    try:
        # Шаг 1: Загружаем фото
        print("📸 Шаг 1: Загрузка фото...")
        photo_id = upload_file_to_hedra(photo_path, HEDRA_API_KEY)
        print(f"✅ Photo uploaded: {photo_id}\n")
        
        # Шаг 2: Загружаем аудио
        print("🎵 Шаг 2: Загрузка аудио...")
        audio_id = upload_file_to_hedra(audio_path, HEDRA_API_KEY)
        print(f"✅ Audio uploaded: {audio_id}\n")
        
        # Шаг 3: Генерируем видео
        print("🎬 Шаг 3: Генерация видео...")
        result = generate_video_hedra(photo_id, audio_id, HEDRA_API_KEY)
        
        job_id = result.get("job_id") or result.get("id")
        if not job_id:
            print(f"❌ Ошибка: job_id не найден в ответе")
            print(f"Response: {json.dumps(result, indent=2)}")
            sys.exit(1)
        
        print(f"✅ Generation started! Job ID: {job_id}\n")
        
        # Шаг 4: Ждем готовности
        final_result = check_video_status(job_id, HEDRA_API_KEY, max_wait_minutes=10)
        
        if final_result and final_result.get("status") in ["completed", "done"]:
            video_url = final_result.get("video_url") or final_result.get("url")
            if video_url:
                print("\n" + "=" * 70)
                print("✅ ВИДЕО ГОТОВО!")
                print("=" * 70)
                print(f"\n🎬 Video URL: {video_url}")
                print(f"\n💡 Скачать видео:")
                print(f"   curl -o video.mp4 {video_url}")
            else:
                print("⚠️  Видео готово, но URL не найден")
                print(f"Response: {json.dumps(final_result, indent=2)}")
        else:
            print("\n❌ Видео не готово или произошла ошибка")
            if final_result:
                print(f"Status: {final_result.get('status')}")
                print(f"Response: {json.dumps(final_result, indent=2)}")
    
    except requests.exceptions.HTTPError as e:
        print(f"\n❌ HTTP Error: {e}")
        if hasattr(e.response, 'text'):
            print(f"Response: {e.response.text[:500]}")
        print("\n💡 Возможно, API Hedra имеет другую структуру.")
        print("   Проверьте документацию и адаптируйте скрипт.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

