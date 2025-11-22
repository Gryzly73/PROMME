"""
Диагностика проблемы создания аватара из фото в HeyGen API

Проверяет различные endpoint'ы, форматы запросов и варианты создания аватара.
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

def test_endpoint(api_key, endpoint, method="GET", data=None, files=None, headers=None):
    """Тестирует endpoint и возвращает детальную информацию"""
    if headers is None:
        headers = {"X-Api-Key": api_key}
    
    try:
        if method == "GET":
            response = requests.get(endpoint, headers=headers, timeout=10)
        elif method == "POST":
            response = requests.post(endpoint, headers=headers, json=data, files=files, timeout=10)
        else:
            return {"error": f"Unknown method: {method}"}
        
        return {
            "status_code": response.status_code,
            "status_text": response.reason,
            "headers": dict(response.headers),
            "url": response.url,
            "text": response.text[:500] if response.text else "",
            "json": response.json() if response.headers.get('content-type', '').startswith('application/json') else None
        }
    except Exception as e:
        return {"error": str(e)}

def main():
    api_key = os.environ.get("HEYGEN_API_KEY")
    if not api_key:
        print("❌ HEYGEN_API_KEY не найден")
        return
    
    print("="*70)
    print("ДИАГНОСТИКА СОЗДАНИЯ АВАТАРА ИЗ ФОТО В HEYGEN API")
    print("="*70)
    print(f"API Key: {api_key[:20]}...{api_key[-5:] if len(api_key) > 25 else '***'}")
    print()
    
    # Список endpoint'ов для проверки
    endpoints_to_test = [
        {
            "name": "v1/avatar.create_from_photo (точка)",
            "url": "https://api.heygen.com/v1/avatar.create_from_photo",
            "method": "POST"
        },
        {
            "name": "v1/avatar/create_from_photo (слеш)",
            "url": "https://api.heygen.com/v1/avatar/create_from_photo",
            "method": "POST"
        },
        {
            "name": "v2/avatar/create_from_photo",
            "url": "https://api.heygen.com/v2/avatar/create_from_photo",
            "method": "POST"
        },
        {
            "name": "v1/avatar.create (Instant Avatar)",
            "url": "https://api.heygen.com/v1/avatar.create",
            "method": "POST"
        },
        {
            "name": "v1/avatars (список)",
            "url": "https://api.heygen.com/v2/avatars",
            "method": "GET"
        }
    ]
    
    headers = {
        "X-Api-Key": api_key,
        "Accept": "application/json"
    }
    
    print("📋 ТЕСТ 1: Проверка доступности endpoint'ов")
    print("-"*70)
    
    for endpoint_info in endpoints_to_test:
        print(f"\n{endpoint_info['name']}:")
        print(f"   URL: {endpoint_info['url']}")
        print(f"   Method: {endpoint_info['method']}")
        
        # Для POST запросов пробуем с минимальными данными
        if endpoint_info['method'] == "POST":
            # Пробуем разные варианты
            test_cases = [
                {
                    "name": "С пустым файлом",
                    "files": {"photo": ("test.jpg", b"fake_image_data", "image/jpeg")},
                    "data": {"name": "test"}
                },
                {
                    "name": "Только JSON (без файла)",
                    "data": {"name": "test", "photo_url": "test"}
                },
                {
                    "name": "Multipart form data",
                    "files": {"image": ("test.jpg", b"fake", "image/jpeg")},
                    "data": {"name": "test"}
                }
            ]
            
            for test_case in test_cases:
                print(f"   Пробую: {test_case['name']}...", end=" ")
                result = test_endpoint(
                    api_key,
                    endpoint_info['url'],
                    method="POST",
                    files=test_case.get("files"),
                    data=test_case.get("data"),
                    headers=headers
                )
                
                if "error" in result:
                    print(f"❌ Ошибка: {result['error']}")
                else:
                    status = result['status_code']
                    if status == 200:
                        print(f"✅ {status}")
                    elif status == 404:
                        print(f"❌ {status} (Not Found)")
                    elif status == 400:
                        print(f"⚠️  {status} (Bad Request - endpoint существует, но данные неверны)")
                    elif status == 401:
                        print(f"⚠️  {status} (Unauthorized - нужна авторизация)")
                    elif status == 403:
                        print(f"⚠️  {status} (Forbidden - нет доступа)")
                    else:
                        print(f"⚠️  {status}")
                    
                    if status != 404 and result.get('text'):
                        print(f"      Ответ: {result['text'][:100]}")
        else:
            # GET запрос
            result = test_endpoint(
                api_key,
                endpoint_info['url'],
                method="GET",
                headers=headers
            )
            
            if "error" in result:
                print(f"   ❌ Ошибка: {result['error']}")
            else:
                status = result['status_code']
                if status == 200:
                    print(f"   ✅ {status} OK")
                    if result.get('json'):
                        data = result['json']
                        if isinstance(data, list):
                            print(f"      Получено элементов: {len(data)}")
                        elif isinstance(data, dict):
                            print(f"      Ключи: {list(data.keys())[:5]}")
                else:
                    print(f"   ⚠️  {status} {result.get('status_text', '')}")
    
    print()
    print("="*70)
    print("📋 ТЕСТ 2: Проверка документации API")
    print("-"*70)
    print("Проверяю доступные endpoint'ы через список аватаров...")
    
    # Получаем список аватаров для проверки структуры API
    avatars_url = "https://api.heygen.com/v2/avatars"
    result = test_endpoint(api_key, avatars_url, method="GET", headers=headers)
    
    if result.get('status_code') == 200:
        print("✅ Список аватаров доступен")
        avatars = result.get('json', [])
        if avatars and len(avatars) > 0:
            print(f"   Получено аватаров: {len(avatars)}")
            # Показываем структуру первого аватара
            first_avatar = avatars[0]
            print(f"   Структура аватара:")
            for key in list(first_avatar.keys())[:10]:
                value = first_avatar[key]
                if isinstance(value, (str, int, bool)):
                    print(f"      {key}: {value}")
                else:
                    print(f"      {key}: {type(value).__name__}")
    else:
        print(f"❌ Не удалось получить список аватаров: {result.get('status_code')}")
    
    print()
    print("="*70)
    print("📋 ТЕСТ 3: Проверка других методов создания")
    print("-"*70)
    
    # Проверяем, есть ли другие способы создания аватара
    alternative_endpoints = [
        "https://api.heygen.com/v1/avatar",
        "https://api.heygen.com/v2/avatar",
        "https://api.heygen.com/v1/avatars/create",
        "https://api.heygen.com/v2/avatars/create",
    ]
    
    for alt_url in alternative_endpoints:
        print(f"Пробую: {alt_url}...", end=" ")
        result = test_endpoint(api_key, alt_url, method="GET", headers=headers)
        if "error" not in result:
            status = result['status_code']
            if status == 200:
                print(f"✅ {status}")
            elif status == 404:
                print(f"❌ {status}")
            else:
                print(f"⚠️  {status}")
        else:
            print(f"❌ {result['error']}")
    
    print()
    print("="*70)
    print("📊 ВЫВОДЫ И РЕКОМЕНДАЦИИ")
    print("="*70)
    print()
    print("Если все endpoint'ы возвращают 404:")
    print("   • Создание аватара из фото через API недоступно")
    print("   • Используйте веб-интерфейс: https://www.heygen.com/app/avatar")
    print("   • Или используйте готовые аватары из списка")
    print()
    print("Если какой-то endpoint возвращает 400:")
    print("   • Endpoint существует, но формат запроса неверный")
    print("   • Нужно проверить документацию HeyGen API")
    print()
    print("Если возвращается 401 или 403:")
    print("   • Проблема с авторизацией или правами доступа")
    print("   • Проверьте API ключ и права аккаунта")
    print("="*70)

if __name__ == "__main__":
    main()

