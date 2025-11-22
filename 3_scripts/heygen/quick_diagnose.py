"""
Быстрая диагностика проблемы создания аватара
"""
import os
import sys
import requests
from pathlib import Path
from dotenv import load_dotenv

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

headers = {"X-Api-Key": api_key}

print("="*70)
print("БЫСТРАЯ ДИАГНОСТИКА HEYGEN API")
print("="*70)
print()

# Тест 1: Проверка работоспособности API
print("1. Проверка списка аватаров (v2/avatars)...")
try:
    r = requests.get("https://api.heygen.com/v2/avatars", headers=headers, timeout=10)
    print(f"   Status: {r.status_code}")
    if r.status_code == 200:
        print("   ✅ API работает")
        avatars = r.json()
        print(f"   Получено аватаров: {len(avatars) if isinstance(avatars, list) else 'N/A'}")
    else:
        print(f"   ❌ Ошибка: {r.status_code}")
except Exception as e:
    print(f"   ❌ Ошибка: {e}")

print()

# Тест 2: Проверка endpoint'ов для создания
endpoints = [
    ("v1/avatar.create_from_photo", "https://api.heygen.com/v1/avatar.create_from_photo"),
    ("v1/avatar/create_from_photo", "https://api.heygen.com/v1/avatar/create_from_photo"),
    ("v2/avatar/create_from_photo", "https://api.heygen.com/v2/avatar/create_from_photo"),
]

print("2. Проверка endpoint'ов для создания аватара из фото:")
for name, url in endpoints:
    print(f"   {name}...", end=" ")
    try:
        # Минимальный тестовый запрос
        r = requests.post(
            url,
            headers=headers,
            files={"photo": ("test.jpg", b"fake", "image/jpeg")},
            data={"name": "test"},
            timeout=5
        )
        if r.status_code == 404:
            print("❌ 404 (Not Found)")
        elif r.status_code == 400:
            print(f"⚠️  {r.status_code} (Bad Request - endpoint существует!)")
        elif r.status_code == 401:
            print(f"⚠️  {r.status_code} (Unauthorized)")
        elif r.status_code == 403:
            print(f"⚠️  {r.status_code} (Forbidden)")
        else:
            print(f"⚠️  {r.status_code}")
    except requests.exceptions.Timeout:
        print("⏱️  Timeout")
    except Exception as e:
        print(f"❌ {str(e)[:30]}")

print()
print("="*70)
print("ВЫВОД:")
print("="*70)
print("Если все endpoint'ы возвращают 404 → создание из фото недоступно через API")
print("Если какой-то возвращает 400 → endpoint существует, но формат запроса неверный")
print("="*70)

