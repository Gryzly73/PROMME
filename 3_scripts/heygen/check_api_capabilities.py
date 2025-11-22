"""
Проверка возможностей HeyGen API - какие endpoint'ы доступны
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
print("ПРОВЕРКА ДОСТУПНЫХ ENDPOINT'ОВ HEYGEN API")
print("="*70)
print()

# Список известных endpoint'ов для проверки
known_endpoints = {
    "GET": [
        ("/v2/avatars", "Список аватаров"),
        ("/v1/avatars", "Список аватаров (v1)"),
        ("/v1/avatar.list", "Список аватаров (старый формат)"),
    ],
    "POST": [
        ("/v1/avatar.create", "Создание аватара (из видео)"),
        ("/v1/avatar.create_from_photo", "Создание из фото (точка)"),
        ("/v1/avatar/create_from_photo", "Создание из фото (слеш)"),
        ("/v2/avatar/create_from_photo", "Создание из фото (v2)"),
        ("/v2/video/generate", "Генерация видео"),
        ("/v1/asset", "Загрузка asset (аудио)"),
    ]
}

base_url = "https://api.heygen.com"

print("📋 Проверка GET endpoint'ов:")
print("-"*70)
for endpoint, description in known_endpoints["GET"]:
    url = base_url + endpoint
    print(f"{description}:")
    print(f"   {url}...", end=" ")
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            print(f"✅ {r.status_code}")
        elif r.status_code == 404:
            print(f"❌ {r.status_code} (Not Found)")
        else:
            print(f"⚠️  {r.status_code} {r.reason}")
    except Exception as e:
        print(f"❌ Ошибка: {str(e)[:30]}")
    print()

print()
print("📋 Проверка POST endpoint'ов:")
print("-"*70)
for endpoint, description in known_endpoints["POST"]:
    url = base_url + endpoint
    print(f"{description}:")
    print(f"   {url}...", end=" ")
    try:
        # Минимальный тестовый запрос
        if "video/generate" in endpoint:
            # Для генерации видео нужен правильный payload
            r = requests.post(url, headers=headers, json={}, timeout=5)
        elif "asset" in endpoint:
            # Для загрузки asset нужен файл
            r = requests.post(url, headers=headers, data=b"test", timeout=5)
        else:
            # Для создания аватара
            r = requests.post(
                url,
                headers=headers,
                files={"photo": ("test.jpg", b"fake", "image/jpeg")},
                data={"name": "test"},
                timeout=5
            )
        
        if r.status_code == 200:
            print(f"✅ {r.status_code}")
        elif r.status_code == 400:
            print(f"⚠️  {r.status_code} (Bad Request - endpoint СУЩЕСТВУЕТ!)")
            print(f"      Ответ: {r.text[:150]}")
        elif r.status_code == 404:
            print(f"❌ {r.status_code} (Not Found)")
        elif r.status_code == 401:
            print(f"⚠️  {r.status_code} (Unauthorized)")
        elif r.status_code == 403:
            print(f"⚠️  {r.status_code} (Forbidden)")
        else:
            print(f"⚠️  {r.status_code} {r.reason}")
    except Exception as e:
        print(f"❌ Ошибка: {str(e)[:30]}")
    print()

print()
print("="*70)
print("АНАЛИЗ:")
print("="*70)
print()
print("✅ 200 = Endpoint работает")
print("⚠️  400 = Endpoint существует, но нужен правильный формат")
print("❌ 404 = Endpoint не существует")
print("⚠️  401/403 = Проблема с авторизацией или правами")
print()
print("Если все endpoint'ы создания аватара = 404:")
print("   → Создание аватара через API НЕДОСТУПНО")
print("   → Используйте веб-интерфейс: https://www.heygen.com/app/avatar")
print("="*70)

