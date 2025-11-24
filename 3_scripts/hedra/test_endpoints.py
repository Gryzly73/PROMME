"""
Тестирование доступности и структуры Hedra API endpoints.

Проверяет различные варианты endpoints и показывает, какие из них доступны.
"""

import sys
import os
import json
import requests
from pathlib import Path

# Добавляем путь к корню проекта
sys.path.insert(0, str(Path(__file__).parent.parent))

# Загрузка API ключа из .env
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / "config" / ".env"
    load_dotenv(env_path)
except:
    pass

HEDRA_API_KEY = os.environ.get("HEDRA_API_KEY")
# Базовый URL из рабочего GitHub репозитория
# Источник: https://github.com/ShmuelRonen/ComfyUI_Hedra
HEDRA_BASE = os.environ.get("HEDRA_API_BASE", "https://api.hedra.com/web-app/public")


def test_endpoint(method: str, endpoint: str, headers: dict = None, data: dict = None, files: dict = None):
    """Тестирует endpoint и возвращает результат."""
    try:
        if method == "GET":
            resp = requests.get(endpoint, headers=headers, timeout=10)
        elif method == "POST":
            if files:
                resp = requests.post(endpoint, headers=headers, files=files, data=data, timeout=30)
            else:
                resp = requests.post(endpoint, headers=headers, json=data, timeout=30)
        else:
            resp = requests.request(method, endpoint, headers=headers, json=data, timeout=10)
        
        result = {
            "status_code": resp.status_code,
            "headers": dict(resp.headers),
            "text": resp.text[:500],
        }
        
        try:
            result["json"] = resp.json()
        except:
            pass
        
        return result
    except Exception as e:
        return {"error": str(e)}


def main():
    if not HEDRA_API_KEY:
        print("❌ HEDRA_API_KEY не найден")
        sys.exit(1)
    
    print("=" * 70)
    print("ТЕСТИРОВАНИЕ HEDRA API ENDPOINTS")
    print("=" * 70)
    print()
    print(f"Базовый URL: {HEDRA_BASE}")
    print(f"API ключ: {HEDRA_API_KEY[:20]}...{HEDRA_API_KEY[-5:] if len(HEDRA_API_KEY) > 25 else ''}")
    print()
    
    headers = {
        "Authorization": f"Bearer {HEDRA_API_KEY}"
    }
    
    # Тестируем различные endpoints
    print("🔍 Тестирование endpoints...")
    print("-" * 70)
    
    # 1. Проверка базового API
    print("\n1. Проверка базового API:")
    result = test_endpoint("GET", HEDRA_BASE)
    print(f"   GET {HEDRA_BASE}")
    print(f"   Статус: {result.get('status_code', 'Error')}")
    if "error" in result:
        print(f"   Ошибка: {result['error']}")
    elif result.get("status_code") == 200:
        print(f"   ✅ API доступен")
        if "json" in result:
            print(f"   Ответ: {json.dumps(result['json'], indent=2, ensure_ascii=False)[:200]}")
    
    # 2. Проверка /assets (загрузка файлов)
    print("\n2. Проверка /assets (загрузка файлов):")
    endpoints_to_test = [
        f"{HEDRA_BASE}/assets",  # Основной endpoint из документации
        f"{HEDRA_BASE}/v1/assets",  # С версией API
        f"{HEDRA_BASE}/assets/upload",  # Альтернативный вариант
    ]
    
    for endpoint in endpoints_to_test:
        print(f"\n   Тестируем: {endpoint}")
        
        # GET запрос (может вернуть список или информацию)
        result_get = test_endpoint("GET", endpoint, headers=headers)
        print(f"      GET: HTTP {result_get.get('status_code', 'Error')}")
        if result_get.get('status_code') == 200:
            print(f"      ✅ Endpoint доступен (GET)")
            if "json" in result_get:
                print(f"      Структура ответа: {list(result_get['json'].keys())[:5]}")
        elif result_get.get('status_code') == 401:
            print(f"      ⚠️  Требуется авторизация (ключ может быть невалидным)")
        elif result_get.get('status_code') == 404:
            print(f"      ❌ Endpoint не найден (404)")
        elif result_get.get('status_code') == 405:
            print(f"      ⚠️  Метод GET не поддерживается, но endpoint существует")
        
        # POST запрос (для загрузки)
        # Создаем тестовый файл в памяти
        from io import BytesIO
        test_file = BytesIO(b"test content")
        test_file.name = "test.jpg"
        
        result_post = test_endpoint("POST", endpoint, headers=headers, files={"file": test_file})
        print(f"      POST: HTTP {result_post.get('status_code', 'Error')}")
        if result_post.get('status_code') == 200 or result_post.get('status_code') == 201:
            print(f"      ✅ Endpoint работает для загрузки!")
            if "json" in result_post:
                print(f"      Структура ответа: {json.dumps(result_post['json'], indent=6, ensure_ascii=False)[:300]}")
        elif result_post.get('status_code') == 400:
            error_detail = result_post.get('json', {}).get('detail', result_post.get('text', '')[:100])
            print(f"      ⚠️  Bad Request: {error_detail}")
            print(f"      💡 Endpoint существует, но нужен правильный формат запроса")
        elif result_post.get('status_code') == 401:
            print(f"      ⚠️  Unauthorized - проверьте API ключ")
        elif result_post.get('status_code') == 404:
            print(f"      ❌ Endpoint не найден (404)")
        elif result_post.get('status_code') == 405:
            print(f"      ⚠️  Метод POST не поддерживается")
        elif "error" in result_post:
            print(f"      ❌ Ошибка: {result_post['error']}")
    
    # 3. Проверка /generations
    print("\n3. Проверка /generations (генерация видео):")
    generation_endpoints = [
        f"{HEDRA_BASE}/generations",  # Основной endpoint из документации
        f"{HEDRA_BASE}/v1/generations",  # С версией API
    ]
    
    for endpoint in generation_endpoints:
        print(f"\n   Тестируем: {endpoint}")
        
        # GET запрос (может вернуть список генераций)
        result_get = test_endpoint("GET", endpoint, headers=headers)
        print(f"      GET: HTTP {result_get.get('status_code', 'Error')}")
        if result_get.get('status_code') == 200:
            print(f"      ✅ Endpoint доступен (GET)")
            if "json" in result_get:
                print(f"      Структура ответа: {list(result_get['json'].keys())[:5] if isinstance(result_get['json'], dict) else 'List'}")
        elif result_get.get('status_code') == 401:
            print(f"      ⚠️  Требуется авторизация")
        elif result_get.get('status_code') == 404:
            print(f"      ❌ Endpoint не найден (404)")
        
        # POST запрос (для создания генерации)
        test_payload = {
            "type": "video",
            "model": "character-3",
            "start_keyframe_id": "test_id",
            "audio_id": "test_id",
            "resolution": "720p"
        }
        
        result_post = test_endpoint("POST", endpoint, headers=headers, data=test_payload)
        print(f"      POST: HTTP {result_post.get('status_code', 'Error')}")
        if result_post.get('status_code') == 200 or result_post.get('status_code') == 201:
            print(f"      ✅ Endpoint работает для генерации!")
            if "json" in result_post:
                print(f"      Структура ответа: {json.dumps(result_post['json'], indent=6, ensure_ascii=False)[:300]}")
        elif result_post.get('status_code') == 400:
            error_detail = result_post.get('json', {}).get('detail', result_post.get('text', '')[:200])
            print(f"      ⚠️  Bad Request: {error_detail}")
            print(f"      💡 Endpoint существует, но нужны валидные ID")
        elif result_post.get('status_code') == 401:
            print(f"      ⚠️  Unauthorized - проверьте API ключ")
        elif result_post.get('status_code') == 404:
            print(f"      ❌ Endpoint не найден (404)")
    
    # 4. Проверка других возможных endpoints
    print("\n4. Проверка других endpoints:")
    other_endpoints = [
        f"{HEDRA_BASE}/v1",
        f"{HEDRA_BASE}/v1/health",
        f"{HEDRA_BASE}/v1/me",
        f"{HEDRA_BASE}/v1/user",
        f"{HEDRA_BASE}/docs",
        f"{HEDRA_BASE}/api-docs",
    ]
    
    for endpoint in other_endpoints:
        result = test_endpoint("GET", endpoint, headers=headers)
        status = result.get('status_code', 'Error')
        if status == 200:
            print(f"   ✅ {endpoint}: HTTP {status}")
        elif status == 401:
            print(f"   ⚠️  {endpoint}: HTTP {status} (требуется авторизация)")
        elif status == 404:
            print(f"   ❌ {endpoint}: HTTP {status}")
        else:
            print(f"   ⚠️  {endpoint}: HTTP {status}")
    
    print()
    print("=" * 70)
    print("РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ")
    print("=" * 70)
    print()
    print("💡 Рекомендации:")
    print("   1. Если endpoint возвращает 401 - проверьте API ключ")
    print("   2. Если endpoint возвращает 404 - endpoint не существует или изменился")
    print("   3. Если endpoint возвращает 400 - endpoint существует, но нужен правильный формат")
    print("   4. Если endpoint возвращает 405 - метод не поддерживается, но endpoint существует")
    print()


if __name__ == "__main__":
    main()

