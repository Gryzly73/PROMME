"""
Генерация видео через D-ID API
Альтернатива HeyGen для прямой генерации из фото и аудио.

D-ID поддерживает прямую генерацию без создания постоянного аватара.

✅ ПОДДЕРЖКА РУССКОГО ЯЗЫКА:
- D-ID поддерживает более 120 языков, включая русский
- Синхронизация губ работает с русской речью
- Рекомендуется протестировать качество для вашего случая

Требования:
1. Зарегистрируйтесь на https://studio.d-id.com
2. Получите API ключ в Settings → API Keys
3. Установите переменную окружение: D_ID_API_KEY=your_key
   Или укажите ключ в файле config/.env

✅ АВТОМАТИЧЕСКАЯ ЗАГРУЗКА ФАЙЛОВ (рекомендуется):
Для автоматической загрузки файлов настройте Cloudinary (бесплатный план):
1. Зарегистрируйтесь на https://cloudinary.com (бесплатно)
2. Получите учетные данные из Dashboard:
   - Cloud Name (например: dqqjgjcow)
   - API Key
   - API Secret
   
3. Установите переменные окружения (ВАРИАНТ 1 - через URL):
   CLOUDINARY_URL=cloudinary://api_key:api_secret@cloud_name
   
   Пример:
   CLOUDINARY_URL=cloudinary://123456789:abcdefghijklmnop@dqqjgjcow
   
   Или добавьте в config/.env:
   CLOUDINARY_URL=cloudinary://api_key:api_secret@cloud_name
   
   ИЛИ (ВАРИАНТ 2 - отдельные переменные):
   CLOUDINARY_CLOUD_NAME=your_cloud_name
   CLOUDINARY_API_KEY=your_api_key
   CLOUDINARY_API_SECRET=your_api_secret
   
   Или добавьте в config/.env:
   CLOUDINARY_CLOUD_NAME=your_cloud_name
   CLOUDINARY_API_KEY=your_api_key
   CLOUDINARY_API_SECRET=your_api_secret

После настройки Cloudinary скрипт будет автоматически загружать файлы!

💡 Где найти Cloud Name:
   - В Dashboard Cloudinary вверху страницы
   - Или в URL: https://console.cloudinary.com/console/c/YOUR_CLOUD_NAME
   - Или в CLOUDINARY_URL после символа @
"""

import requests
import json
import sys
import os
import time
from pathlib import Path

# Для обрезки аудио
try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False

# Для обработки изображений
try:
    from PIL import Image, ImageOps
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

# Попытка загрузить API ключ из .env файла
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / "config" / ".env"
    if env_path.exists():
        load_dotenv(env_path)
        print(f"✅ .env файл загружен: {env_path}")
    else:
        print(f"⚠️  .env файл не найден: {env_path}")
        # Пробуем альтернативные пути
        alt_paths = [
            Path(__file__).parent.parent.parent / "config" / ".env",
            Path(__file__).parent / ".env",
            Path.cwd() / "config" / ".env",
        ]
        for alt_path in alt_paths:
            if alt_path.exists():
                load_dotenv(alt_path)
                print(f"✅ .env файл найден по альтернативному пути: {alt_path}")
                break
except Exception as e:
    print(f"⚠️  Ошибка при загрузке .env: {e}")

D_ID_API_KEY = os.environ.get("D_ID_API_KEY")
D_ID_BASE = "https://api.d-id.com"

# Cloudinary API (опционально, для автоматической загрузки)
# Можно использовать либо CLOUDINARY_URL, либо отдельные переменные
CLOUDINARY_URL = os.environ.get("CLOUDINARY_URL")
CLOUDINARY_CLOUD_NAME = os.environ.get("CLOUDINARY_CLOUD_NAME")
CLOUDINARY_API_KEY = os.environ.get("CLOUDINARY_API_KEY")
CLOUDINARY_API_SECRET = os.environ.get("CLOUDINARY_API_SECRET")

# Если указан CLOUDINARY_URL, извлекаем из него значения
if CLOUDINARY_URL and not all([CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET]):
    # Формат: cloudinary://api_key:api_secret@cloud_name
    try:
        original_url = CLOUDINARY_URL
        
        # ИСПРАВЛЕНИЕ: Убираем двойной префикс CLOUDINARY_URL=
        # Если в строке есть "CLOUDINARY_URL=", извлекаем только значение после последнего =
        if "CLOUDINARY_URL=" in CLOUDINARY_URL:
            print(f"⚠️  Обнаружен двойной префикс CLOUDINARY_URL= в .env файле")
            print(f"   Исходное значение: {CLOUDINARY_URL[:80]}...")
            # Находим последнее вхождение "CLOUDINARY_URL=" и берем все после него
            last_index = CLOUDINARY_URL.rfind("CLOUDINARY_URL=")
            if last_index != -1:
                CLOUDINARY_URL = CLOUDINARY_URL[last_index + len("CLOUDINARY_URL="):].strip()
                print(f"   Исправленное значение: {CLOUDINARY_URL[:80]}...")
        
        # Также проверяем, если есть просто "=" в начале (без cloudinary://)
        if "=" in CLOUDINARY_URL and not CLOUDINARY_URL.startswith("cloudinary://"):
            # Берем последнюю часть после всех =
            parts = CLOUDINARY_URL.split("=")
            if len(parts) > 1:
                CLOUDINARY_URL = parts[-1].strip()
                print(f"   Дополнительная очистка: {CLOUDINARY_URL[:80]}...")
        
        # Проверяем, что Cloud Name не содержит "CLOUDINARY_URL="
        if CLOUDINARY_CLOUD_NAME and ("CLOUDINARY_URL=" in CLOUDINARY_CLOUD_NAME or "=" in CLOUDINARY_CLOUD_NAME):
            print(f"⚠️  Cloud Name содержит неправильные символы - исправляем...")
            print(f"   Исходное значение: {CLOUDINARY_CLOUD_NAME}")
            # Извлекаем только cloud_name (после @ или после последнего =)
            if "@" in CLOUDINARY_CLOUD_NAME:
                CLOUDINARY_CLOUD_NAME = CLOUDINARY_CLOUD_NAME.split("@")[-1].strip()
            elif "=" in CLOUDINARY_CLOUD_NAME:
                # Берем последнюю часть после всех =
                parts = CLOUDINARY_CLOUD_NAME.split("=")
                CLOUDINARY_CLOUD_NAME = parts[-1].strip()
            print(f"   Исправленное значение: {CLOUDINARY_CLOUD_NAME}")
        
        if CLOUDINARY_URL.startswith("cloudinary://"):
            # Убираем префикс cloudinary://
            url_part = CLOUDINARY_URL.replace("cloudinary://", "").strip()
            # Разделяем на части: api_key:api_secret@cloud_name
            if "@" in url_part:
                credentials, cloud_name = url_part.split("@", 1)
                if ":" in credentials:
                    api_key, api_secret = credentials.split(":", 1)
                    CLOUDINARY_CLOUD_NAME = cloud_name.strip()
                    CLOUDINARY_API_KEY = api_key.strip()
                    CLOUDINARY_API_SECRET = api_secret.strip()
                    print(f"✅ Cloudinary credentials успешно извлечены!")
                    print(f"   Cloud Name: {CLOUDINARY_CLOUD_NAME}")
                    print(f"   API Key: {CLOUDINARY_API_KEY[:10]}...")
                else:
                    print(f"⚠️  CLOUDINARY_URL не содержит ':' для разделения API Key и Secret")
            else:
                print(f"⚠️  CLOUDINARY_URL не содержит '@' для разделения credentials и cloud_name")
        else:
            print(f"⚠️  CLOUDINARY_URL не начинается с 'cloudinary://'")
            print(f"   Текущее значение: {CLOUDINARY_URL[:100]}")
            print(f"   Ожидаемый формат: cloudinary://api_key:api_secret@cloud_name")
    except Exception as e:
        print(f"⚠️  Ошибка при парсинге CLOUDINARY_URL: {e}")
        import traceback
        print(traceback.format_exc()[:300])

# Отладочная информация
if CLOUDINARY_CLOUD_NAME or CLOUDINARY_API_KEY or CLOUDINARY_API_SECRET or CLOUDINARY_URL:
    print(f"\n📋 Cloudinary настройки:")
    print(f"   CLOUDINARY_URL: {CLOUDINARY_URL[:80] + '...' if CLOUDINARY_URL and len(CLOUDINARY_URL) > 80 else CLOUDINARY_URL or 'НЕ УСТАНОВЛЕН'}")
    print(f"   Cloud Name: {CLOUDINARY_CLOUD_NAME or 'НЕ УСТАНОВЛЕН'}")
    print(f"   API Key: {'УСТАНОВЛЕН' if CLOUDINARY_API_KEY else 'НЕ УСТАНОВЛЕН'}")
    print(f"   API Secret: {'УСТАНОВЛЕН' if CLOUDINARY_API_SECRET else 'НЕ УСТАНОВЛЕН'}")
    
    # Проверяем, что Cloud Name не содержит неправильные символы
    if CLOUDINARY_CLOUD_NAME and ("=" in CLOUDINARY_CLOUD_NAME or "CLOUDINARY_URL" in CLOUDINARY_CLOUD_NAME):
        print(f"\n   ❌ ОШИБКА: Cloud Name содержит неправильные символы!")
        print(f"   Текущее значение: {CLOUDINARY_CLOUD_NAME}")
        print(f"   Это означает, что в .env файле неправильный формат.")
        print(f"   Проверьте файл: 3_scripts/config/.env")
        print(f"   Должно быть: CLOUDINARY_URL=cloudinary://api_key:api_secret@cloud_name")
        print(f"   Или отдельно:")
        print(f"   CLOUDINARY_CLOUD_NAME=cloud_name")
        print(f"   CLOUDINARY_API_KEY=api_key")
        print(f"   CLOUDINARY_API_SECRET=api_secret")
    
    if not all([CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET]):
        print(f"   ⚠️  Не все параметры Cloudinary установлены!")


def upload_audio_to_temp_hosting(file_path: str) -> str:
    """Загружает аудио файл на временный хостинг и возвращает URL."""
    # Варианты для аудио:
    # 1. Transfer.sh - простой файловый хостинг
    # 2. File.io - временный хостинг
    # 3. 0x0.st - простой файловый хостинг
    
    print(f"   Пробуем загрузить аудио на временный хостинг...")
    
    # Вариант 1: Transfer.sh (простой, без API ключа)
    try:
        print(f"   Пробуем transfer.sh...")
        with open(file_path, "rb") as f:
            file_data = f.read()
            resp = requests.put(
                f"https://transfer.sh/{os.path.basename(file_path)}",
                data=file_data,
                headers={"Max-Downloads": "1", "Max-Days": "7"},
                timeout=30
            )
        
        if resp.status_code == 200:
            url = resp.text.strip()
            print(f"✅ Загружено на transfer.sh: {url}")
            return url
    except Exception as e:
        print(f"   ⚠️  transfer.sh не сработал: {e}")
    
    # Вариант 2: 0x0.st
    try:
        print(f"   Пробуем 0x0.st...")
        with open(file_path, "rb") as f:
            files = {"file": (os.path.basename(file_path), f, "audio/mpeg")}
            resp = requests.post("https://0x0.st", files=files, timeout=30)
        
        if resp.status_code == 200:
            url = resp.text.strip()
            if url.startswith("http"):
                print(f"✅ Загружено на 0x0.st: {url}")
                return url
    except Exception as e:
        print(f"   ⚠️  0x0.st не сработал: {e}")
    
    # Вариант 3: File.io
    try:
        print(f"   Пробуем file.io...")
        with open(file_path, "rb") as f:
            files = {"file": f}
            resp = requests.post("https://file.io", files=files, timeout=30)
        
        if resp.status_code == 200:
            result = resp.json()
            if result.get("success") and result.get("link"):
                url = result["link"]
                print(f"✅ Загружено на file.io: {url}")
                return url
    except Exception as e:
        print(f"   ⚠️  file.io не сработал: {e}")
    
    return None


def upload_to_cloudinary(file_path: str) -> str:
    """Загружает файл на Cloudinary и возвращает URL."""
    if not all([CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET]):
        return None
    
    try:
        import hashlib
        
        # Cloudinary использует подпись для безопасности
        timestamp = str(int(time.time()))
        
        # Определяем тип ресурса
        is_image = file_path.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))
        resource_type = "image" if is_image else "raw"  # raw для аудио
        
        # Формируем строку для подписи (только timestamp для простой загрузки)
        signature_string = f"timestamp={timestamp}{CLOUDINARY_API_SECRET}"
        signature = hashlib.sha1(signature_string.encode()).hexdigest()
        
        # Загружаем файл
        upload_url = f"https://api.cloudinary.com/v1_1/{CLOUDINARY_CLOUD_NAME}/{resource_type}/upload"
        
        with open(file_path, "rb") as f:
            files = {"file": (os.path.basename(file_path), f)}
            data = {
                "api_key": CLOUDINARY_API_KEY,
                "timestamp": timestamp,
                "signature": signature,
            }
            
            print(f"   Загружаем на Cloudinary...")
            resp = requests.post(upload_url, files=files, data=data, timeout=30)
        
        if resp.status_code == 200:
            result = resp.json()
            if "secure_url" in result:
                url = result["secure_url"]
                print(f"✅ Загружено на Cloudinary: {url[:60]}...")
                return url
            elif "url" in result:
                url = result["url"]
                print(f"✅ Загружено на Cloudinary: {url[:60]}...")
                return url
        else:
            print(f"   ⚠️  Cloudinary вернул ошибку {resp.status_code}: {resp.text[:200]}")
    except Exception as e:
        print(f"   ⚠️  Cloudinary не сработал: {str(e)[:200]}")
    
    return None


def upload_to_imgur(file_path: str) -> str:
    """Загружает файл на Imgur и возвращает URL."""
    # Imgur API для загрузки изображений (бесплатно, без регистрации для небольших файлов)
    # Для аудио нужно использовать другой сервис
    
    is_image = file_path.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))
    
    if not is_image:
        # Для аудио Imgur не подходит, используем data URL или другой сервис
        return None
    
    try:
        import base64
        url = "https://api.imgur.com/3/image"
        
        # Проверяем размер файла (Imgur ограничение ~10MB для бесплатного аккаунта)
        file_size = os.path.getsize(file_path)
        if file_size > 10 * 1024 * 1024:  # 10MB
            print(f"   ⚠️  Файл слишком большой для Imgur ({file_size / 1024 / 1024:.1f}MB)")
            return None
        
        with open(file_path, "rb") as f:
            file_data = f.read()
            base64_data = base64.b64encode(file_data).decode('utf-8')
        
        headers = {
            "Authorization": "Client-ID 546c25a59b58ad7"  # Публичный клиент ID Imgur
        }
        
        payload = {
            "image": base64_data,
            "type": "base64"
        }
        
        print(f"   Загружаем на Imgur (размер: {file_size / 1024:.1f}KB)...")
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        
        if resp.status_code == 200:
            result = resp.json()
            if result.get("success") and "data" in result:
                imgur_url = result["data"].get("link")
                if imgur_url:
                    print(f"✅ Загружено на Imgur: {imgur_url}")
                    return imgur_url
                else:
                    print(f"   ⚠️  Imgur вернул успех, но URL не найден")
                    print(f"   Response: {json.dumps(result, indent=2)[:300]}")
        else:
            error_text = resp.text[:300] if hasattr(resp, 'text') else str(resp.status_code)
            print(f"   ⚠️  Imgur вернул ошибку {resp.status_code}: {error_text}")
            
    except requests.exceptions.RequestException as e:
        print(f"   ⚠️  Ошибка сети при загрузке на Imgur: {e}")
    except Exception as e:
        print(f"   ⚠️  Ошибка загрузки на Imgur: {e}")
        import traceback
        print(f"   Детали: {traceback.format_exc()[:200]}")
    
    return None


def upload_image_to_alternative_hosting(file_path: str) -> str:
    """Пробует альтернативные хостинги для изображений."""
    # Пробуем другие сервисы для изображений
    # Вариант 1: 0x0.st (работает и для изображений) - с User-Agent
    try:
        print(f"   Пробуем 0x0.st для изображения...")
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        with open(file_path, "rb") as f:
            files = {"file": (os.path.basename(file_path), f, "image/jpeg")}
            resp = requests.post("https://0x0.st", files=files, headers=headers, timeout=30)
        
        if resp.status_code == 200:
            url = resp.text.strip()
            if url.startswith("http"):
                print(f"✅ Загружено на 0x0.st: {url}")
                return url
            else:
                print(f"   ⚠️  0x0.st вернул неожиданный ответ: {url[:100]}")
        else:
            print(f"   ⚠️  0x0.st вернул ошибку {resp.status_code}: {resp.text[:200]}")
    except requests.exceptions.SSLError as e:
        print(f"   ⚠️  0x0.st SSL ошибка: {str(e)[:100]}")
    except Exception as e:
        print(f"   ⚠️  0x0.st не сработал: {str(e)[:200]}")
    
    # Вариант 2: File.io
    try:
        print(f"   Пробуем file.io для изображения...")
        with open(file_path, "rb") as f:
            files = {"file": (os.path.basename(file_path), f, "image/jpeg")}
            resp = requests.post("https://file.io", files=files, timeout=30)
        
        if resp.status_code == 200:
            try:
                result = resp.json()
                if result.get("success") and result.get("link"):
                    url = result["link"]
                    print(f"✅ Загружено на file.io: {url}")
                    return url
                else:
                    print(f"   ⚠️  file.io вернул ошибку: {result}")
            except json.JSONDecodeError:
                print(f"   ⚠️  file.io вернул не JSON ответ: {resp.text[:200]}")
        else:
            print(f"   ⚠️  file.io вернул ошибку {resp.status_code}: {resp.text[:200]}")
    except Exception as e:
        print(f"   ⚠️  file.io не сработал: {str(e)[:200]}")
    
    # Вариант 3: Catbox.moe (простой хостинг файлов)
    try:
        print(f"   Пробуем catbox.moe для изображения...")
        with open(file_path, "rb") as f:
            files = {"fileToUpload": (os.path.basename(file_path), f, "image/jpeg")}
            data = {"reqtype": "fileupload"}
            resp = requests.post("https://catbox.moe/api.php", files=files, data=data, timeout=30)
        
        if resp.status_code == 200:
            url = resp.text.strip()
            if url.startswith("http"):
                print(f"✅ Загружено на catbox.moe: {url}")
                return url
            else:
                print(f"   ⚠️  catbox.moe вернул неожиданный ответ: {url[:100]}")
    except Exception as e:
        print(f"   ⚠️  catbox.moe не сработал: {str(e)[:200]}")
    
    # Вариант 3: Transfer.sh (с обработкой SSL ошибок)
    try:
        print(f"   Пробуем transfer.sh для изображения...")
        with open(file_path, "rb") as f:
            file_data = f.read()
            # Пробуем без SSL верификации, если есть проблемы
            resp = requests.put(
                f"https://transfer.sh/{os.path.basename(file_path)}",
                data=file_data,
                headers={"Max-Downloads": "1", "Max-Days": "7"},
                timeout=30,
                verify=False  # Отключаем SSL верификацию для transfer.sh
            )
        
        if resp.status_code == 200:
            url = resp.text.strip()
            print(f"✅ Загружено на transfer.sh: {url}")
            return url
    except requests.exceptions.SSLError:
        # Если SSL не работает, пробуем HTTP вместо HTTPS
        try:
            print(f"   Пробуем transfer.sh через HTTP...")
            with open(file_path, "rb") as f:
                file_data = f.read()
                resp = requests.put(
                    f"http://transfer.sh/{os.path.basename(file_path)}",
                    data=file_data,
                    headers={"Max-Downloads": "1", "Max-Days": "7"},
                    timeout=30
                )
            
            if resp.status_code == 200:
                url = resp.text.strip()
                print(f"✅ Загружено на transfer.sh (HTTP): {url}")
                return url
        except Exception as e:
            print(f"   ⚠️  transfer.sh (HTTP) не сработал: {str(e)[:200]}")
    except Exception as e:
        print(f"   ⚠️  transfer.sh не сработал: {str(e)[:200]}")
    
    return None


def upload_to_temp_hosting(file_path: str) -> str:
    """Загружает файл на временный хостинг и возвращает URL."""
    is_image = file_path.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))
    
    print(f"📤 Загружаем файл на временный хостинг...")
    
    # ПРИОРИТЕТ 1: Cloudinary (если настроен) - самый надежный
    cloudinary_url = upload_to_cloudinary(file_path)
    if cloudinary_url:
        return cloudinary_url
    
    # ПРИОРИТЕТ 2: Для изображений пробуем Imgur, затем альтернативы
    if is_image:
        imgur_url = upload_to_imgur(file_path)
        if imgur_url:
            return imgur_url
        
        # Если Imgur не сработал, пробуем альтернативы
        alt_url = upload_image_to_alternative_hosting(file_path)
        if alt_url:
            return alt_url
    
    # Для аудио пробуем временные хостинги
    if not is_image:
        audio_url = upload_audio_to_temp_hosting(file_path)
        if audio_url:
            return audio_url
    
    # Если ничего не сработало - это проблема
    print(f"\n" + "="*70)
    print(f"❌ АВТОМАТИЧЕСКАЯ ЗАГРУЗКА НЕ РАБОТАЕТ")
    print(f"="*70)
    print(f"\nВсе бесплатные хостинги блокируют автоматические загрузки.")
    print(f"\n💡 РЕШЕНИЕ: Настройте Cloudinary для автоматической загрузки")
    print(f"\n📋 НАСТРОЙКА CLOUDINARY (бесплатный план):")
    print(f"\n   1️⃣  Зарегистрируйтесь на https://cloudinary.com (бесплатно)")
    print(f"   2️⃣  Получите учетные данные из Dashboard:")
    print(f"      - Cloud Name")
    print(f"      - API Key")
    print(f"      - API Secret")
    print(f"\n   3️⃣  Установите переменные окружения:")
    print(f"      CLOUDINARY_CLOUD_NAME=your_cloud_name")
    print(f"      CLOUDINARY_API_KEY=your_api_key")
    print(f"      CLOUDINARY_API_SECRET=your_api_secret")
    print(f"\n   Или добавьте в config/.env:")
    print(f"      CLOUDINARY_CLOUD_NAME=your_cloud_name")
    print(f"      CLOUDINARY_API_KEY=your_api_key")
    print(f"      CLOUDINARY_API_SECRET=your_api_secret")
    print(f"\n   После настройки Cloudinary скрипт будет автоматически загружать файлы!")
    print(f"\n" + "="*70)
    print(f"\n⚠️  Альтернатива: Используйте URL напрямую")
    print(f"   python d_id_generate.py <photo_url> <audio_url>")
    print(f"\n" + "="*70)
    
    # Не падаем с ошибкой, а просто выходим с кодом 1
    sys.exit(1)


def upload_file_to_did(file_path: str, api_key: str) -> str:
    """Загружает файл (фото или аудио) на временный хостинг и возвращает URL.
    
    D-ID API требует URL файла, а не прямую загрузку.
    Загружаем файл на временный хостинг (Imgur для фото, transfer.sh/0x0.st/file.io для аудио).
    
    Если file_path уже является URL (начинается с http:// или https://), возвращает его как есть.
    """
    print(f"📤 Подготовка файла для D-ID...")
    
    # Если это уже URL, возвращаем его
    if file_path.startswith("http://") or file_path.startswith("https://"):
        print(f"✅ Используем предоставленный URL: {file_path[:80]}...")
        return file_path
    
    # Загружаем файл на временный хостинг и получаем публичный URL
    file_url = upload_to_temp_hosting(file_path)
    
    return file_url


def generate_video_did(photo_url: str, audio_url: str, api_key: str, 
                      resolution: str = None, background: str = None, 
                      preset: str = None) -> dict:
    """
    Генерирует видео через D-ID API из фото и аудио.
    
    Args:
        photo_url: URL изображения
        audio_url: URL аудио файла
        api_key: D-ID API ключ
        resolution: Разрешение видео (например, "720x1280" для 9:16)
        background: Тип фона ("original", "color", "blur", "transparent")
        preset: Preset для видео (например, "portrait")
    """
    url = f"{D_ID_BASE}/talks"
    
    headers = {
        "Authorization": f"Basic {api_key}",
        "Content-Type": "application/json"
    }
    
    # Проверяем, что URL не data URL (D-ID не поддерживает data URLs)
    if photo_url.startswith("data:") or audio_url.startswith("data:"):
        print(f"   ❌ Ошибка: D-ID не поддерживает data URLs")
        print(f"   💡 Нужны реальные HTTP URL. Загрузите файлы на внешний хостинг.")
        raise ValueError("D-ID требует реальные HTTP URL, а не data URLs")
    
    # Базовый формат запроса D-ID
    payload = {
        "source_url": photo_url,
        "script": {
            "type": "audio",
            "audio_url": audio_url
        }
    }
    
    # ПРИМЕЧАНИЕ: D-ID автоматически обрезает изображение до лица
    # Параметры API для отключения этого могут не работать
    # Лучшее решение - подготовить изображение правильно (лицо в верхней части)
    # Попробуем добавить параметры, но они могут быть проигнорированы
    if background == "original":
        # Если используется оригинальный фон, пробуем добавить параметры для сохранения всего изображения
        crop_hints = {
            "preserve_full_image": True,
            "crop_mode": "none",  # Попробуем отключить обрезку
        }
        
        # Добавляем в config, если он есть
        if "result_config" in payload:
            payload["result_config"].update(crop_hints)
        elif "config" in payload:
            payload["config"].update(crop_hints)
    
    # Добавляем конфигурацию, если указаны параметры
    # D-ID API может использовать разные форматы, пробуем несколько вариантов
    config_variants = []
    
    if resolution or preset or background:
        # Вариант 1: result_config (может быть правильный формат)
        result_config = {}
        if resolution:
            if "x" in resolution:
                width, height = resolution.split("x")
                result_config["resolution"] = {"width": int(width), "height": int(height)}
                # Также пробуем как строку
                result_config["resolution_str"] = resolution
            else:
                result_config["resolution"] = resolution
        
        if preset:
            result_config["preset"] = preset
        
        if background:
            if background == "original":
                result_config["background"] = {"type": "original"}
            elif background == "color":
                result_config["background"] = {"type": "color", "value": "#000000"}
            elif background == "blur":
                result_config["background"] = {"type": "blur", "intensity": 0.5}
            elif background == "transparent":
                result_config["background"] = {"type": "transparent"}
            else:
                result_config["background"] = {"type": "color", "value": background}
        
        config_variants.append(("result_config", result_config))
        
        # Вариант 2: result_video_config
        if result_config:
            config_variants.append(("result_video_config", result_config.copy()))
        
        # Вариант 3: config (оригинальный вариант)
        config_variants.append(("config", result_config.copy()))
        
        # Вариант 4: Параметры на верхнем уровне
        top_level = {}
        if resolution and "x" in resolution:
            width, height = resolution.split("x")
            top_level["width"] = int(width)
            top_level["height"] = int(height)
        if preset:
            top_level["preset"] = preset
        if background and background != "original":
            top_level["background"] = background
        if top_level:
            config_variants.append(("top_level", top_level))
    
    # Пробуем первый вариант (result_config - наиболее вероятный)
    if config_variants:
        config_name, config_data = config_variants[0]
        payload[config_name] = config_data
        
        print(f"⚙️  Конфигурация видео (используем '{config_name}'):")
        if "resolution" in config_data or "resolution_str" in config_data:
            res = config_data.get("resolution") or config_data.get("resolution_str")
            print(f"   Разрешение: {res}")
        if "preset" in config_data:
            print(f"   Preset: {config_data['preset']}")
        if "background" in config_data:
            print(f"   Фон: {config_data['background']}")
    
    print(f"🎬 Generating video with D-ID...")
    print(f"   Photo URL: {photo_url[:80]}...")
    print(f"   Audio URL: {audio_url[:80]}...")
    
    # Показываем полный payload для отладки
    print(f"\n📋 Payload для API:")
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    print()
    
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        
        # Если ошибка, показываем детали
        if resp.status_code != 201:
            print(f"❌ HTTP {resp.status_code}: {resp.text[:500]}")
            resp.raise_for_status()
        
        result = resp.json()
        print(f"✅ Запрос успешен!")
        return result
        
    except requests.exceptions.HTTPError as e:
        error_text = e.response.text if hasattr(e.response, 'text') else str(e)
        print(f"\n❌ HTTP Error {e.response.status_code}: {error_text[:500]}")
        
        if e.response.status_code == 400:
            print(f"\n💡 Ошибка 400 может означать:")
            print(f"   - Неподдерживаемые параметры в config")
            print(f"   - Неверный формат разрешения или фона")
            print(f"   - Попробуйте без параметров config для базовой генерации")
        
        if e.response.status_code == 500:
            print(f"\n💡 Ошибка 500 может означать:")
            print(f"   - D-ID не поддерживает формат URL (попробуйте другой хостинг)")
            print(f"   - Проблема на стороне сервера D-ID")
            print(f"   - Неверный формат файла")
        
        raise
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        raise


def check_did_balance(api_key: str) -> dict:
    """
    Проверяет баланс/кредиты аккаунта D-ID через API.
    
    Args:
        api_key: D-ID API ключ
    
    Returns:
        Словарь с информацией о балансе или ошибкой
    """
    headers = {"Authorization": f"Basic {api_key}"}
    
    # Пробуем разные возможные endpoints для проверки баланса
    endpoints_to_try = [
        f"{D_ID_BASE}/account",
        f"{D_ID_BASE}/user",
        f"{D_ID_BASE}/balance",
        f"{D_ID_BASE}/credits",
        f"{D_ID_BASE}/usage",
        f"{D_ID_BASE}/v1/account",
        f"{D_ID_BASE}/v1/user",
        f"{D_ID_BASE}/v1/balance",
    ]
    
    print(f"🔍 Проверяем баланс D-ID аккаунта...")
    print("-" * 70)
    
    for endpoint in endpoints_to_try:
        try:
            resp = requests.get(endpoint, headers=headers, timeout=10)
            
            if resp.status_code == 200:
                result = resp.json()
                print(f"✅ Успешно! Endpoint: {endpoint}")
                return {"success": True, "endpoint": endpoint, "data": result}
            elif resp.status_code == 401:
                print(f"⚠️  Неавторизован (401) на {endpoint}")
                continue
            elif resp.status_code == 404:
                # Endpoint не существует, пробуем следующий
                continue
            else:
                print(f"⚠️  HTTP {resp.status_code} на {endpoint}: {resp.text[:200]}")
                continue
                
        except requests.exceptions.RequestException as e:
            # Пробуем следующий endpoint
            continue
    
    # Если ни один endpoint не сработал, пробуем получить информацию из ошибки при создании talks
    print(f"\n💡 Прямой endpoint для баланса не найден.")
    print(f"   Попробуем получить информацию через попытку создания talks...")
    
    # Пробуем создать тестовый запрос, чтобы увидеть ошибку с балансом
    test_url = f"{D_ID_BASE}/talks"
    test_payload = {
        "source_url": "https://example.com/test.jpg",  # Несуществующий URL
        "script": {
            "type": "text",
            "input": "test"
        }
    }
    
    try:
        resp = requests.post(test_url, headers=headers, json=test_payload, timeout=10)
        
        if resp.status_code == 402:
            error_data = resp.json()
            print(f"✅ Получена информация об ошибке баланса:")
            return {"success": False, "error": "insufficient_credits", "details": error_data}
        elif resp.status_code == 400:
            # Это нормально - мы использовали тестовые данные
            print(f"⚠️  Тестовый запрос вернул 400 (ожидаемо)")
        else:
            print(f"⚠️  Неожиданный статус: {resp.status_code}")
            
    except Exception as e:
        print(f"⚠️  Ошибка при тестовом запросе: {e}")
    
    return {
        "success": False,
        "message": "Не удалось найти endpoint для проверки баланса. Проверьте баланс в веб-интерфейсе: https://studio.d-id.com"
    }


def check_video_status(talk_id: str, api_key: str, max_wait_minutes: int = 10) -> dict:
    """Проверяет статус генерации видео."""
    url = f"{D_ID_BASE}/talks/{talk_id}"
    headers = {"Authorization": f"Basic {api_key}"}
    
    start_time = time.time()
    max_wait_seconds = max_wait_minutes * 60
    
    print(f"\n⏳ Waiting for video generation (max {max_wait_minutes} minutes)...")
    
    while time.time() - start_time < max_wait_seconds:
        resp = requests.get(url, headers=headers, timeout=10)
        resp.raise_for_status()
        result = resp.json()
        
        status = result.get("status", "unknown")
        print(f"   Status: {status}")
        
        if status == "done":
            print(f"✅ Video ready!")
            return result
        elif status == "error":
            print(f"❌ Generation failed")
            return result
        
        time.sleep(5)
    
    print(f"⏱️  Timeout after {max_wait_minutes} minutes")
    return None


def prepare_image_for_portrait(image_path: str, output_path: str = None, 
                                target_ratio: tuple = (9, 16),
                                crop_mode: str = "smart",
                                add_padding: bool = True,
                                face_position: str = "top") -> str:
    """
    Подготавливает изображение для вертикального видео 9:16.
    Создает изображение с большим контекстом, чтобы D-ID захватил больше чем только лицо.
    
    Args:
        image_path: Путь к исходному изображению
        output_path: Путь для сохранения обработанного изображения (опционально)
        target_ratio: Целевое соотношение сторон (ширина, высота)
        crop_mode: Режим обрезки:
            - "smart": обрезает снизу, сохраняя верх (для портретов)
            - "center": обрезает по центру
            - "top": обрезает снизу, оставляя верх
        add_padding: Добавлять padding для большего контекста
        face_position: Позиция лица в кадре:
            - "top": лицо в верхней части (30-40% сверху)
            - "center": лицо по центру
            - "upper_third": лицо в верхней трети
    
    Returns:
        Путь к обработанному изображению
    """
    if not PIL_AVAILABLE:
        print("⚠️  Библиотека PIL/Pillow не установлена. Не могу обработать изображение.")
        print("💡 Установите: pip install Pillow")
        return image_path
    
    try:
        print(f"\n🖼️  Подготовка изображения для формата {target_ratio[0]}:{target_ratio[1]}...")
        print(f"   Исходный файл: {image_path}")
        print(f"   Режим обрезки: {crop_mode}")
        
        # Открываем изображение
        img = Image.open(image_path)
        original_width, original_height = img.size
        original_ratio = original_width / original_height
        target_ratio_value = target_ratio[0] / target_ratio[1]
        
        print(f"   Исходный размер: {original_width}x{original_height} (соотношение {original_ratio:.2f})")
        print(f"   Целевое соотношение: {target_ratio_value:.2f} ({target_ratio[0]}:{target_ratio[1]})")
        
        # Вычисляем размеры для обрезки
        if original_ratio > target_ratio_value:
            # Изображение шире - обрезаем по ширине (по центру или слева)
            new_width = int(original_height * target_ratio_value)
            new_height = original_height
            
            if crop_mode == "smart" or crop_mode == "top":
                # Для портретов обрезаем по центру ширины
                left = (original_width - new_width) // 2
            else:
                left = (original_width - new_width) // 2
            
            top = 0
            right = left + new_width
            bottom = original_height
            
        else:
            # Изображение выше - обрезаем по высоте
            new_width = original_width
            new_height = int(original_width / target_ratio_value)
            left = 0
            right = original_width
            
            if crop_mode == "smart" or crop_mode == "top":
                # Обрезаем снизу, сохраняя верх (голова и туловище)
                top = 0
                bottom = new_height
                print(f"   💡 Обрезаем снизу, сохраняя верхнюю часть (голова + туловище)")
            else:
                # Обрезаем по центру
                top = (original_height - new_height) // 2
                bottom = top + new_height
        
        # Обрезаем изображение
        cropped_img = img.crop((left, top, right, bottom))
        
        print(f"   Обрезано до: {new_width}x{new_height}")
        print(f"   Область обрезки: ({left}, {top}) - ({right}, {bottom})")
        
        # ВАЖНО: D-ID автоматически обрезает до лица и центрирует на нем
        # Стратегия: создаем изображение где лицо занимает только верхнюю часть (30-40%),
        # а остальное пространство заполнено туловищем и фоном, чтобы D-ID захватил больше контекста
        
        if add_padding:
            if face_position == "top" or face_position == "upper_third":
                # Стратегия: лицо в верхней части, много контекста снизу
                # Увеличиваем изображение, добавляя padding снизу
                # Это создаст ситуацию, где лицо будет в верхней части, а туловище видно ниже
                
                # Вычисляем, сколько места нужно для лица (верхние 35-40%)
                face_area_height = int(new_height * 0.35)
                
                # Добавляем padding снизу - это увеличит общий размер и "отодвинет" лицо вверх
                # относительно центра, но оставит много контекста внизу
                padding_bottom = int(new_height * 0.8)  # 80% padding снизу для большого контекста
                final_height = new_height + padding_bottom
                
                # Создаем новое изображение с белым фоном (или можно использовать цвет фона изображения)
                # Определяем цвет фона из нижнего края изображения
                bg_color = 'white'
                try:
                    # Пробуем взять цвет из нижнего правого угла как цвет фона
                    bg_pixel = cropped_img.getpixel((new_width - 1, new_height - 1))
                    if isinstance(bg_pixel, tuple) and len(bg_pixel) >= 3:
                        bg_color = bg_pixel[:3]  # RGB
                except:
                    pass
                
                final_img = Image.new('RGB', (new_width, final_height), color=bg_color)
                
                # Вставляем обрезанное изображение с отступом сверху
                # Это создаст ситуацию, где лицо будет в верхних 15-20% кадра
                final_img.paste(cropped_img, (0, padding_top))
                
                print(f"   💡 РАДИКАЛЬНАЯ стратегия: лицо в верхней части ({face_area_height}px)")
                print(f"   📐 Padding сверху: {padding_top}px, снизу: {padding_bottom}px")
                print(f"   📐 Это создаст изображение где лицо занимает ~{int(new_height/final_height*100)}% кадра")
                print(f"   ⚠️  Если это не сработает, D-ID API не подходит для этой задачи")
                print(f"   📐 Размер с padding: {new_width}x{final_height}")
                cropped_img = final_img
                new_height = final_height
                
            elif face_position == "center":
                # Добавляем padding сверху и снизу равномерно
                padding = int(new_height * 0.5)  # 50% padding с каждой стороны
                final_height = new_height + padding * 2
                
                bg_color = 'white'
                try:
                    bg_pixel = cropped_img.getpixel((new_width - 1, new_height - 1))
                    if isinstance(bg_pixel, tuple) and len(bg_pixel) >= 3:
                        bg_color = bg_pixel[:3]
                except:
                    pass
                
                final_img = Image.new('RGB', (new_width, final_height), color=bg_color)
                final_img.paste(cropped_img, (0, padding))
                
                print(f"   💡 Добавлен padding сверху и снизу ({padding}px) для большего контекста")
                print(f"   📐 Размер с padding: {new_width}x{final_height}")
                cropped_img = final_img
                new_height = final_height
            else:
                # Стандартный подход - padding снизу
                padding_bottom = int(new_height * 0.6)
                final_height = new_height + padding_bottom
                
                bg_color = 'white'
                try:
                    bg_pixel = cropped_img.getpixel((new_width - 1, new_height - 1))
                    if isinstance(bg_pixel, tuple) and len(bg_pixel) >= 3:
                        bg_color = bg_pixel[:3]
                except:
                    pass
                
                final_img = Image.new('RGB', (new_width, final_height), color=bg_color)
                final_img.paste(cropped_img, (0, 0))
                
                print(f"   💡 Добавлен padding снизу ({padding_bottom}px) для большего контекста")
                print(f"   📐 Размер с padding: {new_width}x{final_height}")
                cropped_img = final_img
                new_height = final_height
        
        # Определяем путь для сохранения
        img_file = Path(image_path)
        if output_path is None:
            output_path = str(img_file.parent / f"{img_file.stem}_9x16{img_file.suffix}")
        
        # Сохраняем обработанное изображение с высоким качеством
        cropped_img.save(output_path, quality=95, optimize=True)
        
        print(f"✅ Изображение подготовлено и сохранено: {output_path}")
        print(f"   📐 Финальный размер: {cropped_img.width}x{cropped_img.height} ({cropped_img.width/cropped_img.height:.2f})")
        return output_path
        
    except Exception as e:
        print(f"⚠️  Ошибка при обработке изображения: {e}")
        import traceback
        print(traceback.format_exc()[:300])
        print(f"💡 Используется исходный файл: {image_path}")
        return image_path


def trim_audio_half(audio_path: str, output_path: str = None) -> str:
    """
    Обрезает аудио файл до половины длительности.
    
    Args:
        audio_path: Путь к исходному аудио файлу
        output_path: Путь для сохранения обрезанного файла (опционально)
    
    Returns:
        Путь к обрезанному файлу
    """
    if not PYDUB_AVAILABLE:
        print("⚠️  Библиотека pydub не установлена. Не могу обрезать аудио.")
        print("💡 Установите: pip install pydub")
        print("💡 Для MP3 также нужен: pip install pydub[mp3] или ffmpeg")
        return audio_path
    
    try:
        print(f"\n✂️  Обрезка аудио файла в 2 раза...")
        print(f"   Исходный файл: {audio_path}")
        
        # Загружаем аудио
        audio = AudioSegment.from_file(audio_path)
        
        # Получаем длительность
        duration_ms = len(audio)
        duration_sec = duration_ms / 1000.0
        half_duration_ms = duration_ms // 2
        
        print(f"   Исходная длительность: {duration_sec:.2f} секунд ({duration_ms} мс)")
        print(f"   Новая длительность: {duration_sec/2:.2f} секунд ({half_duration_ms} мс)")
        
        # Обрезаем до половины
        trimmed_audio = audio[:half_duration_ms]
        
        # Определяем путь для сохранения
        audio_file = Path(audio_path)
        if output_path is None:
            # Создаем имя файла с суффиксом _trimmed
            output_path = str(audio_file.parent / f"{audio_file.stem}_trimmed{audio_file.suffix}")
        
        # Определяем формат для экспорта
        export_format = audio_file.suffix[1:] if audio_file.suffix else "mp3"
        
        # Сохраняем обрезанный файл
        trimmed_audio.export(output_path, format=export_format)
        
        print(f"✅ Аудио обрезано и сохранено: {output_path}")
        return output_path
        
    except Exception as e:
        print(f"⚠️  Ошибка при обрезке аудио: {e}")
        print(f"💡 Используется исходный файл: {audio_path}")
        return audio_path


def download_video(video_url: str, output_path: str = None) -> str:
    """Скачивает видео по URL и сохраняет локально."""
    if output_path is None:
        # Создаем имя файла на основе текущей даты/времени
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = f"video_{timestamp}.mp4"
    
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


def main():
    if not D_ID_API_KEY:
        print("❌ Ошибка: D_ID_API_KEY не найден")
        print("\n💡 Решения:")
        print("   1. Установите переменную окружения: D_ID_API_KEY=your_key")
        print("   2. Добавьте в config/.env: D_ID_API_KEY=your_key")
        print("   3. Получите API ключ на https://studio.d-id.com → Settings → API Keys")
        sys.exit(1)
    
    # Парсим аргументы командной строки
    trim_audio = False
    prepare_image = False
    resolution = None
    background = None
    preset = None
    args_list = sys.argv[1:]
    
    # Проверяем флаги
    if "--trim-audio" in args_list:
        trim_audio = True
        args_list.remove("--trim-audio")
    
    if "--prepare-image" in args_list or "--9x16" in args_list:
        prepare_image = True
        if "--prepare-image" in args_list:
            args_list.remove("--prepare-image")
        if "--9x16" in args_list:
            args_list.remove("--9x16")
    
    # Проверяем параметры видео
    if "--resolution" in args_list:
        idx = args_list.index("--resolution")
        if idx + 1 < len(args_list):
            resolution = args_list[idx + 1]
            args_list.pop(idx)  # Удаляем --resolution
            args_list.pop(idx)  # Удаляем значение
            # Если указано разрешение 9:16, автоматически включаем подготовку изображения
            if "1280" in resolution or "1920" in resolution:
                prepare_image = True
        else:
            print("⚠️  --resolution требует значение (например: 720x1280)")
    
    if "--background" in args_list:
        idx = args_list.index("--background")
        if idx + 1 < len(args_list):
            background = args_list[idx + 1]
            args_list.pop(idx)  # Удаляем --background
            args_list.pop(idx)  # Удаляем значение
        else:
            print("⚠️  --background требует значение (original/color/blur/transparent или hex-цвет)")
    
    if "--preset" in args_list:
        idx = args_list.index("--preset")
        if idx + 1 < len(args_list):
            preset = args_list[idx + 1]
            args_list.pop(idx)  # Удаляем --preset
            args_list.pop(idx)  # Удаляем значение
        else:
            print("⚠️  --preset требует значение (например: portrait)")
    
    if len(args_list) < 2:
        print("❌ Ошибка: Укажите путь к фото и аудио файлам")
        print("\nИспользование:")
        print("  python d_id_generate.py <photo.jpg> <audio.mp3> [output_video.mp4] [--trim-audio]")
        print("  python d_id_generate.py <photo_url> <audio_url> [output_video.mp4] [--trim-audio]")
        print("\nПримеры:")
        print("  python d_id_generate.py driver.jpg audio_driver.mp3")
        print("  python d_id_generate.py driver.jpg audio_driver.mp3 my_video.mp4")
        print("  python d_id_generate.py driver.jpg audio_driver.mp3 --trim-audio")
        print("  python d_id_generate.py driver.jpg audio.mp3 --trim-audio --resolution 720x1280 --background original")
        print("  python d_id_generate.py https://example.com/photo.jpg https://example.com/audio.mp3")
        print("\nПараметры:")
        print("  photo.jpg/photo_url  - путь к фото файлу ИЛИ URL изображения")
        print("  audio.mp3/audio_url  - путь к аудио файлу ИЛИ URL аудио")
        print("  output_video.mp4     - (опционально) имя файла для сохранения видео")
        print("\nОпции:")
        print("  --trim-audio         - обрезать аудио файл в 2 раза перед генерацией")
        print("  --prepare-image      - подготовить изображение к формату 9:16 (обрезать снизу, сохраняя верх)")
        print("  --9x16               - то же, что --prepare-image (короткая форма)")
        print("  --resolution WxH     - разрешение видео (например: 720x1280 для 9:16)")
        print("  --background TYPE    - тип фона: original/color/blur/transparent или hex-цвет (#000000)")
        print("  --preset NAME        - preset для видео (например: portrait)")
        print("\n💡 Для вертикального видео 9:16 рекомендуется использовать:")
        print("   --prepare-image или --9x16 (обрежет изображение до нужного формата)")
        print("\n💡 Если загрузка на хостинг не работает, загрузите файлы вручную")
        print("   и используйте их URL напрямую в качестве параметров")
        sys.exit(1)
    
    photo_path = args_list[0]
    audio_path = args_list[1]
    
    # Показываем текущую рабочую директорию
    current_dir = os.getcwd()
    print(f"📂 Текущая рабочая директория: {current_dir}")
    print()
    
    # Проверяем, являются ли параметры URL
    photo_is_url = photo_path.startswith("http://") or photo_path.startswith("https://")
    audio_is_url = audio_path.startswith("http://") or audio_path.startswith("https://")
    
    if photo_is_url:
        print(f"✅ Фото URL: {photo_path[:80]}...")
    else:
        # Проверяем файлы
        photo_found = os.path.exists(photo_path)
        
        if not photo_found:
            print(f"❌ Файл не найден: {photo_path}")
            print(f"   Искали в: {os.path.abspath(photo_path)}")
            
            # Предлагаем возможные пути
            script_dir = Path(__file__).parent
            possible_locations = [
                script_dir.parent / "heygen" / photo_path,
                script_dir.parent.parent / photo_path,
                Path(photo_path),  # Абсолютный путь
            ]
            
            print("\n💡 Попробуйте указать полный путь или относительный от текущей директории:")
            for loc in possible_locations:
                if loc.exists():
                    print(f"   ✅ Найден: {loc}")
            print()
            sys.exit(1)
        
        print(f"✅ Фото найдено: {os.path.abspath(photo_path)}")
        
        # Подготовка изображения для вертикального формата, если запрошено
        if prepare_image and not photo_is_url:
            # Используем стратегию "top" - лицо в верхней части, много контекста снизу
            # Это поможет D-ID захватить больше изображения, а не только лицо
            photo_path = prepare_image_for_portrait(
                photo_path, 
                crop_mode="smart",
                add_padding=True,
                face_position="top"  # Лицо в верхней части кадра
            )
            print()
    
    if audio_is_url:
        print(f"✅ Аудио URL: {audio_path[:80]}...")
    else:
        audio_found = os.path.exists(audio_path)
        
        if not audio_found:
            print(f"❌ Файл не найден: {audio_path}")
            print(f"   Искали в: {os.path.abspath(audio_path)}")
            
            # Предлагаем возможные пути
            script_dir = Path(__file__).parent
            possible_locations = [
                script_dir.parent / "heygen" / audio_path,
                script_dir.parent.parent / audio_path,
                Path(audio_path),  # Абсолютный путь
            ]
            
            print("\n💡 Попробуйте указать полный путь или относительный от текущей директории:")
            for loc in possible_locations:
                if loc.exists():
                    print(f"   ✅ Найден: {loc}")
            print()
            sys.exit(1)
        
        print(f"✅ Аудио найдено: {os.path.abspath(audio_path)}")
    
    # Обрезка аудио, если запрошено
    if trim_audio and not audio_is_url:
        audio_path = trim_audio_half(audio_path)
        print()
    
    print()
    
    print("=" * 70)
    print("ГЕНЕРАЦИЯ ВИДЕО ЧЕРЕЗ D-ID API")
    print("=" * 70)
    print()
    
    try:
        # Шаг 1: Загружаем фото
        print("📸 Шаг 1: Загрузка фото...")
        photo_url = upload_file_to_did(photo_path, D_ID_API_KEY)
        print(f"✅ Photo uploaded: {photo_url}\n")
        
        # Шаг 2: Загружаем аудио
        print("🎵 Шаг 2: Загрузка аудио...")
        audio_url = upload_file_to_did(audio_path, D_ID_API_KEY)
        print(f"✅ Audio uploaded: {audio_url}\n")
        
        # Шаг 3: Генерируем видео
        print("🎬 Шаг 3: Генерация видео...")
        result = generate_video_did(
            photo_url, 
            audio_url, 
            D_ID_API_KEY,
            resolution=resolution,
            background=background,
            preset=preset
        )
        
        talk_id = result.get("id")
        if not talk_id:
            print(f"❌ Ошибка: talk_id не найден в ответе")
            print(f"Response: {json.dumps(result, indent=2)}")
            sys.exit(1)
        
        print(f"✅ Generation started! Talk ID: {talk_id}\n")
        
        # Шаг 4: Ждем готовности
        final_result = check_video_status(talk_id, D_ID_API_KEY, max_wait_minutes=10)
        
        if final_result and final_result.get("status") == "done":
            # Пробуем разные возможные поля для URL видео
            video_url = (
                final_result.get("result_url") or 
                final_result.get("video_url") or 
                final_result.get("url") or
                final_result.get("mp4") or
                final_result.get("mp4_url")
            )
            
            if video_url:
                print("\n" + "=" * 70)
                print("✅ ВИДЕО ГОТОВО!")
                print("=" * 70)
                print(f"\n🎬 Video URL: {video_url}")
                
                # Шаг 5: Скачиваем видео
                try:
                    # Можно указать имя файла через аргумент, иначе будет автоматическое
                    output_filename = args_list[2] if len(args_list) > 2 else None
                    downloaded_path = download_video(video_url, output_filename)
                    
                    print(f"\n" + "=" * 70)
                    print(f"✅ ВИДЕО СОХРАНЕНО: {downloaded_path}")
                    print("=" * 70)
                except Exception as e:
                    print(f"\n⚠️  Не удалось скачать видео автоматически: {e}")
                    print(f"💡 Скачайте вручную:")
                    print(f"   curl -o video.mp4 {video_url}")
                    print(f"   или откройте в браузере: {video_url}")
            else:
                print("\n⚠️  Видео готово, но URL не найден")
                print(f"Response: {json.dumps(final_result, indent=2)}")
                print(f"\n💡 Проверьте ответ API выше - возможно URL в другом поле")
        else:
            print("\n❌ Видео не готово или произошла ошибка")
            if final_result:
                print(f"Status: {final_result.get('status')}")
                print(f"Response: {json.dumps(final_result, indent=2)}")
    
    except requests.exceptions.HTTPError as e:
        print(f"\n❌ HTTP Error: {e}")
        if hasattr(e.response, 'text'):
            print(f"Response: {e.response.text[:500]}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def main_check_balance():
    """Функция для проверки баланса D-ID."""
    if not D_ID_API_KEY:
        print("❌ Ошибка: D_ID_API_KEY не найден")
        print("\n💡 Решения:")
        print("   1. Установите переменную окружения: D_ID_API_KEY=your_key")
        print("   2. Добавьте в config/.env: D_ID_API_KEY=your_key")
        print("   3. Получите API ключ на https://studio.d-id.com → Settings → API Keys")
        sys.exit(1)
    
    result = check_did_balance(D_ID_API_KEY)
    
    print("\n" + "=" * 70)
    if result.get("success"):
        print("✅ БАЛАНС ПОЛУЧЕН")
        print("=" * 70)
        print(f"\n📋 Данные:")
        print(json.dumps(result.get("data", {}), indent=2, ensure_ascii=False))
    elif result.get("error") == "insufficient_credits":
        print("❌ НЕДОСТАТОЧНО КРЕДИТОВ")
        print("=" * 70)
        print(f"\n📋 Детали:")
        print(json.dumps(result.get("details", {}), indent=2, ensure_ascii=False))
        print(f"\n💡 Пополните баланс на https://studio.d-id.com")
    else:
        print("⚠️  НЕ УДАЛОСЬ ПРОВЕРИТЬ БАЛАНС")
        print("=" * 70)
        print(f"\n{result.get('message', 'Неизвестная ошибка')}")
        print(f"\n💡 Проверьте баланс вручную на https://studio.d-id.com")


if __name__ == "__main__":
    # Если запущен с флагом --check-balance, проверяем баланс
    if "--check-balance" in sys.argv or "-b" in sys.argv:
        main_check_balance()
    else:
        main()

