"""
Генерация видео через Hedra AI API.

Простой кейс: фото + звуковой файл → Hedra → видеофайл на выходе
Без постобработки, просто получаем результат от Hedra.

Использование:
    python hedra/generate_video.py <photo.jpg> <audio.mp3> [output.mp4]
    
Примеры:
    python hedra/generate_video.py driver.jpg audio_driver.mp3
    python hedra/generate_video.py driver.jpg audio_driver.mp3 output.mp4
"""

import sys
import os
import json
import time
import requests
from pathlib import Path
from datetime import datetime

# Добавляем путь к корню проекта для импорта config
sys.path.insert(0, str(Path(__file__).parent.parent))

# Загрузка API ключа из .env
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / "config" / ".env"
    load_dotenv(env_path)
except:
    pass

HEDRA_API_KEY = os.environ.get("HEDRA_API_KEY")
# Базовый URL API Hedra
# Пробуем использовать API v1 (как в generate_video_openai.py)
HEDRA_BASE = os.environ.get("HEDRA_API_BASE", "https://api.hedra.com/v1")
# Альтернативный базовый URL (web-app/public)
HEDRA_BASE_ALT = "https://api.hedra.com/web-app/public"

# Возможные базовые URL для Hedra API
POSSIBLE_BASE_URLS = [
    "https://api.hedra-ai.com",
    "https://api.hedra.com",
    "https://hedra-ai.com/api",
    "https://hedra.com/api",
    "https://api.hedra.ai",
    "https://hedra.ai/api",
    "https://app.hedra-ai.com/api",
    "https://app.hedra.com/api",
]


def find_accessible_base_url():
    """Находит доступный базовый URL для Hedra API."""
    print("🔍 Поиск доступного базового URL...")
    for base_url in POSSIBLE_BASE_URLS:
        try:
            resp = requests.get(base_url, timeout=5)
            if resp.status_code < 500:
                print(f"✅ Найден доступный URL: {base_url}")
                return base_url
        except:
            continue
    print(f"⚠️  Не найден доступный базовый URL, используем: {HEDRA_BASE}")
    return HEDRA_BASE


def upload_file_to_hedra(file_path: str, api_key: str, file_type: str = "image") -> str:
    """
    Загружает файл (фото или аудио) в Hedra используя двухэтапный процесс:
    1. Создает asset через JSON POST на /assets
    2. Загружает файл через multipart POST на /assets/{id}/upload
    
    Источник: https://github.com/ShmuelRonen/ComfyUI_Hedra/blob/main/hedra_nodes.py
    """
    """
    Загружает файл (фото или аудио) в Hedra и возвращает asset ID.
    
    Args:
        file_path: Путь к файлу
        api_key: API ключ Hedra
        file_type: Тип файла ("image" или "audio") - для информационных целей
    
    Returns:
        Asset ID загруженного файла
    """
    # Двухэтапный процесс из реального кода:
    # 1. POST JSON на /assets для создания asset
    # 2. POST multipart на /assets/{id}/upload для загрузки файла
    
    # Для загрузки файлов всегда используем web-app/public (не v1)
    upload_base = "https://api.hedra.com/web-app/public"
    endpoint = f"{upload_base}/assets"
    
    # Заголовки для создания asset (JSON)
    create_headers = {
        'x-api-key': api_key,  # lowercase 'x' как в реальном коде!
        'Content-Type': 'application/json'
    }
    
    # Заголовки для загрузки файла (multipart, без Content-Type)
    upload_headers = {
        'x-api-key': api_key  # lowercase 'x'!
    }
    
    print(f"📤 Загрузка {file_type} файла: {os.path.basename(file_path)}...")
    
    try:
        # Шаг 1: Создать asset через JSON
        print(f"   Шаг 1: Создание asset...")
        file_name = os.path.basename(file_path)
        if file_type == "image":
            asset_name = file_name if file_name.lower().endswith(('.png', '.jpg', '.jpeg')) else f"{file_name}.png"
        else:
            asset_name = file_name if file_name.lower().endswith(('.wav', '.mp3')) else f"{file_name}.wav"
        
        create_payload = {
            "name": asset_name,
            "type": file_type
        }
        
        create_response = requests.post(
            endpoint,
            headers=create_headers,
            json=create_payload,
            timeout=60
        )
        
        print(f"   Создание asset: HTTP {create_response.status_code}")
        
        if create_response.status_code != 200:
            error_msg = create_response.text[:300]
            raise RuntimeError(f"Не удалось создать asset: HTTP {create_response.status_code} - {error_msg}")
        
        asset_data = create_response.json()
        asset_id = asset_data.get("id")
        
        if not asset_id:
            raise RuntimeError(f"Asset создан, но ID не найден в ответе: {asset_data}")
        
        print(f"   ✅ Asset создан, ID: {asset_id}")
        
        # Шаг 2: Загрузить файл в созданный asset
        print(f"   Шаг 2: Загрузка файла...")
        upload_endpoint = f"{endpoint}/{asset_id}/upload"
        
        # Определяем content-type
        if file_type == "image":
            content_type = "image/png" if file_name.lower().endswith('.png') else "image/jpeg"
        else:
            content_type = "audio/wav" if file_name.lower().endswith('.wav') else "audio/mpeg"
        
        # Получаем размер файла для информации
        file_size = os.path.getsize(file_path)
        file_size_mb = file_size / (1024 * 1024)
        print(f"   Размер файла: {file_size_mb:.2f} MB")
        
        # Увеличиваем timeout для больших файлов (1 минута на MB, минимум 5 минут)
        upload_timeout = max(300, int(file_size_mb * 60))
        print(f"   Timeout для загрузки: {upload_timeout} секунд")
        
        with open(file_path, 'rb') as f:
            files = {'file': (file_name, f, content_type)}
            upload_response = requests.post(
                upload_endpoint,
                headers=upload_headers,
                files=files,
                timeout=upload_timeout
            )
        
        print(f"   Загрузка файла: HTTP {upload_response.status_code}")
        
        if upload_response.status_code != 200:
            error_msg = upload_response.text[:300]
            raise RuntimeError(f"Не удалось загрузить файл: HTTP {upload_response.status_code} - {error_msg}")
        
        print(f"✅ {file_type.capitalize()} загружено, Asset ID: {asset_id}")
        return asset_id
        
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Ошибка соединения: {e}")
    except Exception as e:
        raise RuntimeError(f"Ошибка загрузки: {e}")
    
    # Выводим все ошибки
    print(f"\n❌ Все попытки загрузки не удались:")
    for i, error in enumerate(errors[:5], 1):
        print(f"   {i}. {error}")
    if len(errors) > 5:
        print(f"   ... и еще {len(errors) - 5} ошибок")
    
    raise RuntimeError(
        f"Не удалось загрузить {file_type}. Проверьте:\n"
        f"1. Правильность API ключа\n"
        f"2. Доступность API Hedra\n"
        f"3. Документацию Hedra API для правильного endpoint"
    )


def get_audio_duration(audio_path: str) -> float:
    """Получает длительность аудио файла в секундах."""
    try:
        from pydub import AudioSegment
        audio = AudioSegment.from_file(audio_path)
        return len(audio) / 1000.0  # Конвертируем миллисекунды в секунды
    except ImportError:
        # Если pydub недоступен, пробуем через moviepy
        try:
            from moviepy.editor import AudioFileClip
            audio_clip = AudioFileClip(audio_path)
            duration = audio_clip.duration
            audio_clip.close()
            return duration
        except:
            return None
    except Exception:
        return None


def generate_video_hedra(image_id: str, audio_id: str, api_key: str, 
                         resolution: str = "720p", audio_path: str = None) -> dict:
    """
    Генерирует видео через Hedra API из фото и аудио.
    
    Args:
        image_id: Asset ID загруженного фото
        audio_id: Asset ID загруженного аудио
        api_key: API ключ Hedra
        resolution: Разрешение видео (например, "720p", "1080p")
    
    Returns:
        Ответ API с информацией о задаче генерации
    """
    # Пробуем два варианта API: v1 и web-app/public
    api_variants = [
        {
            "name": "API v1",
            "base": "https://api.hedra.com/v1",
            "headers": {"Authorization": f"Bearer {api_key}"},
            "endpoint_gen": "https://api.hedra.com/v1/generations",
            "endpoint_assets": "https://api.hedra.com/web-app/public/assets"  # Для получения duration используем web-app/public
        },
        {
            "name": "API web-app/public",
            "base": "https://api.hedra.com/web-app/public",
            "headers": {"x-api-key": api_key, "Content-Type": "application/json"},
            "endpoint_gen": "https://api.hedra.com/web-app/public/generations",
            "endpoint_assets": "https://api.hedra.com/web-app/public/assets"
        }
    ]
    
    # Получаем duration_ms из audio asset
    print(f"🎬 Шаг 1: Получение duration из audio asset...")
    
    duration_ms = None
    duration_sec = None
    
    try:
        audio_asset_response = requests.get(
            "https://api.hedra.com/web-app/public/assets",
            headers={"x-api-key": api_key},
            params={"type": "audio", "ids": audio_id},
            timeout=30
        )
        
        if audio_asset_response.status_code == 200:
            audio_assets = audio_asset_response.json()
            if audio_assets and len(audio_assets) > 0:
                audio_asset_data = audio_assets[0]
                audio_asset_inner = audio_asset_data.get("asset", {})
                duration_ms = audio_asset_inner.get("duration_ms")
                
                if duration_ms:
                    duration_sec = duration_ms / 1000.0
                    print(f"   ✅ Duration из API: {duration_sec:.2f} сек ({duration_ms} мс)")
                else:
                    print(f"   ⚠️  Duration_ms отсутствует в API")
    except Exception as e:
        print(f"   ⚠️  Ошибка получения audio asset: {e}")
    
    # Если duration не получен из API, пробуем из файла
    if not duration_ms and audio_path:
        duration_sec = get_audio_duration(audio_path)
        if duration_sec:
            duration_ms = int(duration_sec * 1000)
            print(f"   ✅ Duration из файла: {duration_sec:.2f} сек ({duration_ms} мс)")
    
    if not duration_ms:
        raise RuntimeError("Не удалось определить длительность аудио. Установите pydub: pip install pydub")
    
    # Шаг 2: Создание generation request с реальным duration_ms
    print(f"\n🎬 Шаг 2: Создание generation request...")
    print(f"   Фото Asset ID: {image_id}")
    print(f"   Аудио Asset ID: {audio_id}")
    print(f"   Разрешение: {resolution}")
    print(f"   Duration: {duration_sec:.2f} сек ({duration_ms} мс)")
    
    # Получаем model_id
    print(f"   Получение model ID...")
    try:
        models_response = requests.get(
            "https://api.hedra.com/web-app/public/models",
            headers={"x-api-key": api_key},
            timeout=30
        )
        if models_response.status_code == 200:
            models = models_response.json()
            if models:
                model_id = models[0]["id"]
                print(f"   ✅ Model ID: {model_id}")
            else:
                raise RuntimeError("Нет доступных моделей")
        else:
            raise RuntimeError(f"Не удалось получить models: HTTP {models_response.status_code}")
    except Exception as e:
        raise RuntimeError(f"Ошибка получения model ID: {e}")
    
    # Пробуем разные варианты duration_ms согласно документации
    request_variants = []
    
    # Вариант 1: duration_ms = null (согласно документации это допустимо)
    request_variants.append({
        "name": "duration_ms = null (auto из audio_id)",
        "data": {
            "type": "video",
            "ai_model_id": model_id,
            "start_keyframe_id": image_id,
            "audio_id": audio_id,
            "generated_video_inputs": {
                "text_prompt": "Generate a talking avatar",
                "resolution": resolution,
                "aspect_ratio": "16:9",
                "duration_ms": None  # null согласно документации
            }
        }
    })
    
    # Вариант 2: duration_ms в миллисекундах (реальное значение)
    request_variants.append({
        "name": "duration_ms в миллисекундах",
        "data": {
            "type": "video",
            "ai_model_id": model_id,
            "start_keyframe_id": image_id,
            "audio_id": audio_id,
            "generated_video_inputs": {
                "text_prompt": "Generate a talking avatar",
                "resolution": resolution,
                "aspect_ratio": "16:9",
                "duration_ms": duration_ms  # 11285 мс
            }
        }
    })
    
    # Вариант 3: duration_ms в секундах (возможно опечатка в документации)
    # В документации UploadedAudio.duration_ms описание: "Duration of the audio in seconds"
    # Но поле называется duration_ms - возможно нужно в секундах?
    request_variants.append({
        "name": "duration_ms в секундах (возможно опечатка в документации)",
        "data": {
            "type": "video",
            "ai_model_id": model_id,
            "start_keyframe_id": image_id,
            "audio_id": audio_id,
            "generated_video_inputs": {
                "text_prompt": "Generate a talking avatar",
                "resolution": resolution,
                "aspect_ratio": "16:9",
                "duration_ms": int(duration_sec)  # 11 сек (вместо 11285 мс)
            }
        }
    })
    
    # Вариант 4: Без duration_ms вообще (не передаем поле)
    request_variants.append({
        "name": "Без duration_ms (не передаем поле)",
        "data": {
            "type": "video",
            "ai_model_id": model_id,
            "start_keyframe_id": image_id,
            "audio_id": audio_id,
            "generated_video_inputs": {
                "text_prompt": "Generate a talking avatar",
                "resolution": resolution,
                "aspect_ratio": "16:9"
                # НЕТ duration_ms вообще
            }
        }
    })
    
    # Вариант 5: duration_ms = 0 (default согласно документации)
    request_variants.append({
        "name": "duration_ms = 0 (default)",
        "data": {
            "type": "video",
            "ai_model_id": model_id,
            "start_keyframe_id": image_id,
            "audio_id": audio_id,
            "generated_video_inputs": {
                "text_prompt": "Generate a talking avatar",
                "resolution": resolution,
                "aspect_ratio": "16:9",
                "duration_ms": 0  # default согласно документации
            }
        }
    })
    
    # Пробуем варианты по порядку
    endpoint = "https://api.hedra.com/web-app/public/generations"
    headers = {"x-api-key": api_key, "Content-Type": "application/json"}
    
    for variant in request_variants:
        try:
            print(f"\n   Пробуем: {variant['name']}...")
            
            response = requests.post(
                endpoint,
                headers=headers,
                json=variant["data"],
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Генерация начата! (использован вариант: {variant['name']})")
                return result
            else:
                error_msg = response.text
                print(f"   ❌ HTTP {response.status_code}")
                try:
                    error_json = response.json()
                    print(f"   Ответ: {json.dumps(error_json, indent=2, ensure_ascii=False)}")
                except:
                    print(f"   Ответ: {error_msg[:200]}")
        except Exception as e:
            print(f"   ❌ Ошибка: {e}")
            continue
    
    # Если все варианты не сработали
    print(f"\n❌ Все варианты не сработали.")
    if request_variants:
        print(f"   Последний запрос:")
        print(f"   {json.dumps(request_variants[-1]['data'], indent=2, ensure_ascii=False)}")
    raise RuntimeError("Не удалось создать генерацию видео. Проверьте логи выше.")


def check_video_status(generation_id: str, api_key: str, max_wait_minutes: int = 10) -> dict:
    """
    Проверяет статус генерации видео.
    
    Args:
        generation_id: ID генерации
        api_key: API ключ Hedra
        max_wait_minutes: Максимальное время ожидания в минутах
    
    Returns:
        Результат с информацией о готовом видео
    """
    # Пробуем оба варианта API для проверки статуса
    status_endpoints = [
        {
            "name": "API v1",
            "endpoint": f"https://api.hedra.com/v1/generations/{generation_id}",
            "headers": {"Authorization": f"Bearer {api_key}"}
        },
        {
            "name": "web-app/public",
            "endpoint": f"https://api.hedra.com/web-app/public/generations/{generation_id}/status",
            "headers": {"x-api-key": api_key}
        }
    ]
    
    # Используем первый endpoint по умолчанию
    endpoint = status_endpoints[0]["endpoint"]
    headers = status_endpoints[0]["headers"]
    
    start_time = time.time()
    max_wait_seconds = max_wait_minutes * 60
    
    print(f"\n⏳ Ожидание готовности видео (максимум {max_wait_minutes} минут)...")
    
    while time.time() - start_time < max_wait_seconds:
        try:
            resp = requests.get(endpoint, headers=headers, timeout=10)
            
            if resp.status_code == 200:
                result = resp.json()
                
                # Пробуем разные варианты статуса
                status = (
                    result.get("status") or 
                    result.get("state") or
                    result.get("data", {}).get("status") or
                    "unknown"
                )
                
                print(f"   Статус: {status}")
                
                if status == "complete":  # В реальном коде используется "complete"
                    video_url = result.get("url")
                    if video_url:
                        print(f"✅ Видео готово!")
                        return result
                    else:
                        print(f"⚠️  Статус 'complete', но URL не найден")
                elif status in ["error", "failed", "failure"]:
                    print(f"❌ Генерация не удалась")
                    error_msg = result.get("error_message", result.get("error", "Неизвестная ошибка"))
                    print(f"   Ошибка: {error_msg}")
                    return result
                
                # Если статус "processing" или "pending", продолжаем ждать
            elif resp.status_code == 404:
                print(f"⚠️  Генерация не найдена (HTTP 404)")
                return None
            else:
                print(f"⚠️  HTTP {resp.status_code}: {resp.text[:100]}")
                
        except requests.exceptions.RequestException as e:
            print(f"⚠️  Ошибка запроса: {e}")
        
        time.sleep(5)
    
    print(f"⏱️  Превышено время ожидания ({max_wait_minutes} минут)")
    return None


def download_video(video_url: str, output_path: str) -> str:
    """
    Скачивает видео по URL.
    
    Args:
        video_url: URL видео
        output_path: Путь для сохранения
    
    Returns:
        Путь к скачанному файлу
    """
    print(f"📥 Скачивание видео...")
    print(f"   URL: {video_url[:80]}...")
    
    resp = requests.get(video_url, stream=True, timeout=60)
    resp.raise_for_status()
    
    with open(output_path, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            f.write(chunk)
    
    print(f"✅ Видео сохранено: {output_path}")
    return output_path


def main():
    if not HEDRA_API_KEY:
        print("❌ Ошибка: HEDRA_API_KEY не найден")
        print("\n💡 Решения:")
        print("   1. Установите переменную окружения: HEDRA_API_KEY=your_key")
        print("   2. Добавьте в config/.env: HEDRA_API_KEY=your_key")
        print("   3. Получите API ключ на https://www.hedra-ai.com")
        sys.exit(1)
    
    if len(sys.argv) < 3:
        print("❌ Ошибка: Укажите путь к фото и аудио файлам")
        print("\nИспользование:")
        print("  python hedra/generate_video.py <photo.jpg> <audio.mp3> [output.mp4]")
        print("\nПримеры:")
        print("  python hedra/generate_video.py driver.jpg audio_driver.mp3")
        print("  python hedra/generate_video.py driver.jpg audio_driver.mp3 output.mp4")
        sys.exit(1)
    
    photo_path = sys.argv[1]
    audio_path = sys.argv[2]
    output_path = sys.argv[3] if len(sys.argv) > 3 else None
    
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
    print(f"📸 Фото: {photo_path}")
    print(f"🎵 Аудио: {audio_path}")
    print()
    
    # Используем правильный базовый URL из рабочего кода
    print(f"   Базовый URL API: {HEDRA_BASE}\n")
    
    # Проверяем доступность базового API
    print("🔍 Проверка доступности API...")
    try:
        test_response = requests.get(HEDRA_BASE, timeout=5)
        if test_response.status_code == 404:
            print(f"   ⚠️  Базовый URL возвращает 404 (это нормально для API endpoints)")
        elif test_response.status_code < 500:
            print(f"   ✅ Базовый URL доступен: HTTP {test_response.status_code}")
        else:
            print(f"   ⚠️  Базовый URL: HTTP {test_response.status_code}")
    except requests.exceptions.ConnectionError:
        print(f"   ❌ Базовый URL недоступен (ошибка соединения)")
    except:
        print(f"   ⚠️  Не удалось проверить базовый URL, но продолжаем попытки")
    print()
    
    try:
        # Шаг 1: Загружаем фото
        print("📸 Шаг 1: Загрузка фото...")
        photo_id = upload_file_to_hedra(photo_path, HEDRA_API_KEY, file_type="image")
        print(f"✅ Фото загружено: {photo_id}\n")
        
        # Шаг 2: Загружаем аудио
        print("🎵 Шаг 2: Загрузка аудио...")
        audio_id = upload_file_to_hedra(audio_path, HEDRA_API_KEY, file_type="audio")
        print(f"✅ Аудио загружено: {audio_id}\n")
        
        # Шаг 3: Генерируем видео
        print("🎬 Шаг 3: Генерация видео...")
        result = generate_video_hedra(photo_id, audio_id, HEDRA_API_KEY, 
                                     resolution="720p", audio_path=audio_path)
        
        # Получаем generation_id из ответа
        generation_id = (
            result.get("id") or 
            result.get("generation_id") or
            result.get("data", {}).get("id")
        )
        
        if not generation_id:
            print(f"❌ Ошибка: generation_id не найден в ответе")
            print(f"Response: {json.dumps(result, indent=2, ensure_ascii=False)}")
            sys.exit(1)
        
        print(f"✅ Генерация начата! Generation ID: {generation_id}\n")
        
        # Шаг 4: Ждем готовности
        final_result = check_video_status(generation_id, HEDRA_API_KEY, max_wait_minutes=10)
        
        if not final_result:
            print("\n❌ Видео не готово или произошла ошибка")
            sys.exit(1)
        
        # Шаг 5: Получаем URL видео и скачиваем
        video_url = (
            final_result.get("output_url") or
            final_result.get("video_url") or 
            final_result.get("url") or
            final_result.get("download_url") or
            final_result.get("data", {}).get("output_url") or
            final_result.get("data", {}).get("video_url") or
            final_result.get("data", {}).get("url")
        )
        
        if not video_url:
            print("⚠️  Видео готово, но URL не найден")
            print(f"Response: {json.dumps(final_result, indent=2, ensure_ascii=False)}")
            sys.exit(1)
        
        # Определяем путь для сохранения
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"hedra_video_{timestamp}.mp4"
        
        # Скачиваем видео
        print("\n📥 Шаг 5: Скачивание видео...")
        downloaded_path = download_video(video_url, output_path)
        
        print()
        print("=" * 70)
        print("✅ ВИДЕО ГОТОВО!")
        print("=" * 70)
        print(f"\n🎬 Видео сохранено: {os.path.abspath(downloaded_path)}")
        print(f"📊 Размер файла: {os.path.getsize(downloaded_path) / 1024 / 1024:.2f} MB")
        print()
        
    except requests.exceptions.HTTPError as e:
        print(f"\n❌ HTTP Error: {e}")
        if hasattr(e.response, 'text'):
            print(f"Response: {e.response.text[:500]}")
        print("\n💡 Возможно, API Hedra имеет другую структуру.")
        print("   Проверьте документацию и адаптируйте скрипт.")
        print("   Или проверьте правильность API ключа.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

