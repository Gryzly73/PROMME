"""
Детальное тестирование endpoint'ов с разными форматами запросов
"""
import os
import sys
import requests
from pathlib import Path
from dotenv import load_dotenv
import json

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Загружаем .env
env_path = Path(__file__).parent.parent / "config" / ".env"
load_dotenv(env_path)

api_key = os.environ.get("HEYGEN_API_KEY")
if not api_key:
    print("❌ HEYGEN_API_KEY не найден")
    sys.exit(1)

print("="*70)
print("ДЕТАЛЬНОЕ ТЕСТИРОВАНИЕ ENDPOINT'ОВ")
print("="*70)
print()

# Базовые заголовки
base_headers = {
    "X-Api-Key": api_key
}

# Тест 1: Проверка рабочего endpoint (список аватаров)
print("ТЕСТ 1: Проверка рабочего endpoint (для сравнения)")
print("-"*70)
try:
    r = requests.get("https://api.heygen.com/v2/avatars", headers=base_headers, timeout=10)
    print(f"GET /v2/avatars: {r.status_code}")
    if r.status_code == 200:
        print("   ✅ Работает - это эталон для сравнения")
        print(f"   Заголовки запроса: {dict(r.request.headers)}")
except Exception as e:
    print(f"   ❌ Ошибка: {e}")
print()

# Тест 2: Разные варианты endpoint'ов
print("ТЕСТ 2: Разные варианты endpoint'ов")
print("-"*70)

endpoints = [
    "https://api.heygen.com/v1/avatar.create_from_photo",
    "https://api.heygen.com/v1/avatar/create_from_photo",
    "https://api.heygen.com/v2/avatar/create_from_photo",
    "https://api.heygen.com/v1/avatar.create",  # Как для видео
]

for url in endpoints:
    print(f"\n{url}:")
    
    # Вариант 1: Multipart form с photo
    print("   Вариант 1: multipart/form-data с 'photo'...", end=" ")
    try:
        r = requests.post(
            url,
            headers=base_headers,
            files={"photo": ("test.jpg", b"fake_image", "image/jpeg")},
            data={"name": "test"},
            timeout=5
        )
        print(f"{r.status_code}", end="")
        if r.status_code == 400:
            print(" (endpoint существует!)")
            print(f"      Ответ: {r.text[:150]}")
        elif r.status_code != 404:
            print(f" ({r.reason})")
        else:
            print()
    except Exception as e:
        print(f"Ошибка: {str(e)[:30]}")
    
    # Вариант 2: Multipart form с image
    print("   Вариант 2: multipart/form-data с 'image'...", end=" ")
    try:
        r = requests.post(
            url,
            headers=base_headers,
            files={"image": ("test.jpg", b"fake_image", "image/jpeg")},
            data={"name": "test"},
            timeout=5
        )
        print(f"{r.status_code}", end="")
        if r.status_code == 400:
            print(" (endpoint существует!)")
        elif r.status_code != 404:
            print(f" ({r.reason})")
        else:
            print()
    except:
        print("Ошибка")
    
    # Вариант 3: JSON запрос
    print("   Вариант 3: application/json...", end=" ")
    try:
        headers_json = {**base_headers, "Content-Type": "application/json"}
        r = requests.post(
            url,
            headers=headers_json,
            json={"name": "test", "photo": "base64_encoded_or_url"},
            timeout=5
        )
        print(f"{r.status_code}", end="")
        if r.status_code == 400:
            print(" (endpoint существует!)")
            print(f"      Ответ: {r.text[:150]}")
        elif r.status_code != 404:
            print(f" ({r.reason})")
        else:
            print()
    except:
        print("Ошибка")

print()
print("="*70)
print("ТЕСТ 3: Проверка endpoint для Instant Avatar (для сравнения)")
print("-"*70)
# Проверяем endpoint для видео (который точно работает)
instant_avatar_url = "https://api.heygen.com/v1/avatar.create"
print(f"{instant_avatar_url}:")
print("   (Этот endpoint используется для создания из видео)")
try:
    r = requests.post(
        instant_avatar_url,
        headers=base_headers,
        files={"video": ("test.mp4", b"fake_video", "video/mp4")},
        data={"name": "test", "gender": "neutral"},
        timeout=5
    )
    print(f"   Status: {r.status_code}")
    if r.status_code == 400:
        print("   ✅ Endpoint СУЩЕСТВУЕТ (400 = неправильный формат, но endpoint работает)")
        print(f"   Ответ: {r.text[:200]}")
    elif r.status_code == 404:
        print("   ❌ Endpoint не существует")
    else:
        print(f"   ⚠️  {r.status_code} {r.reason}")
except Exception as e:
    print(f"   Ошибка: {e}")

print()
print("="*70)
print("ВЫВОДЫ:")
print("="*70)
print()
print("Если все варианты создания из фото = 404:")
print("   → Endpoint НЕ СУЩЕСТВУЕТ в API")
print("   → Создание из фото недоступно через API")
print()
print("Если Instant Avatar endpoint = 400:")
print("   → Endpoint СУЩЕСТВУЕТ, но требует правильный формат")
print("   → Создание из видео доступно, из фото - нет")
print()
print("РЕКОМЕНДАЦИЯ:")
print("   Используйте веб-интерфейс для создания аватара из фото")
print("   https://www.heygen.com/app/avatar")
print("="*70)

