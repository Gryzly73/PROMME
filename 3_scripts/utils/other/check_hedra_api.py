"""
Проверка доступности и структуры Hedra API.

Этот скрипт проверяет:
1. Существует ли публичный API у Hedra
2. Какие endpoints доступны
3. Какая структура запросов нужна
4. Требуется ли авторизация
"""

import requests
import json
import sys
import os
from pathlib import Path

# Попытка загрузить API ключ из .env файла
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent.parent / "config" / ".env"
    load_dotenv(env_path)
except:
    pass

HEDRA_API_KEY = os.environ.get("HEDRA_API_KEY")
HEDRA_API_BASE = os.environ.get("HEDRA_API_BASE", "https://api.hedra-ai.com")

# Возможные базовые URL для Hedra API
POSSIBLE_BASES = [
    "https://api.hedra-ai.com",
    "https://api.hedra.com",
    "https://hedra-ai.com/api",
    "https://hedra.com/api",
    "https://api.hedra.ai",
    "https://hedra.ai/api",
]


def check_endpoint(url: str, method: str = "GET", headers: dict = None, data: dict = None, timeout: int = 10) -> dict:
    """Проверяет доступность endpoint."""
    result = {
        "url": url,
        "method": method,
        "status": None,
        "accessible": False,
        "response": None,
        "error": None
    }
    
    try:
        if method == "GET":
            resp = requests.get(url, headers=headers, timeout=timeout)
        elif method == "POST":
            resp = requests.post(url, headers=headers, json=data, timeout=timeout)
        elif method == "OPTIONS":
            resp = requests.options(url, headers=headers, timeout=timeout)
        else:
            resp = requests.request(method, url, headers=headers, json=data, timeout=timeout)
        
        result["status"] = resp.status_code
        result["response"] = resp.text[:500]  # Первые 500 символов
        
        # 200-299 - успех
        # 400-499 - endpoint существует, но ошибка запроса
        # 500-599 - серверная ошибка (но endpoint существует)
        if resp.status_code < 500:
            result["accessible"] = True
        
        # Пытаемся распарсить JSON
        try:
            result["json"] = resp.json()
        except:
            pass
            
    except requests.exceptions.ConnectionError:
        result["error"] = "Connection refused - endpoint не существует"
    except requests.exceptions.Timeout:
        result["error"] = "Timeout"
    except requests.exceptions.SSLError:
        result["error"] = "SSL Error - возможно неправильный URL"
    except Exception as e:
        result["error"] = str(e)[:100]
    
    return result


def check_hedra_api():
    """Проверяет доступность Hedra API."""
    
    print("=" * 70)
    print("ПРОВЕРКА HEDRA API")
    print("=" * 70)
    print()
    
    # Шаг 1: Проверка базовых URL
    print("🔍 Шаг 1: Проверка базовых URL...")
    print("-" * 70)
    
    accessible_bases = []
    for base in POSSIBLE_BASES:
        print(f"   Проверяем: {base}...", end=" ")
        result = check_endpoint(base, method="GET")
        
        if result["accessible"]:
            print(f"✅ Доступен (HTTP {result['status']})")
            accessible_bases.append(base)
        elif result["status"]:
            print(f"⚠️  HTTP {result['status']} - возможно требует авторизацию")
            accessible_bases.append(base)
        else:
            print(f"❌ {result.get('error', 'Недоступен')}")
    
    if not accessible_bases:
        print("\n❌ Ни один базовый URL не доступен")
        print("💡 Возможные причины:")
        print("   1. Hedra не предоставляет публичный API")
        print("   2. API доступен только для корпоративных клиентов")
        print("   3. API находится по другому адресу")
        print("   4. Требуется специальная регистрация")
        return None
    
    print(f"\n✅ Найдено доступных базовых URL: {len(accessible_bases)}")
    base_url = accessible_bases[0]
    print(f"   Используем: {base_url}\n")
    
    # Шаг 2: Проверка возможных endpoints
    print("🔍 Шаг 2: Проверка возможных endpoints...")
    print("-" * 70)
    
    # Различные варианты headers
    headers_variants = [
        {},  # Без авторизации
    ]
    
    if HEDRA_API_KEY:
        headers_variants.extend([
            {"Authorization": f"Bearer {HEDRA_API_KEY}"},
            {"Authorization": f"Basic {HEDRA_API_KEY}"},
            {"X-API-Key": HEDRA_API_KEY},
            {"api-key": HEDRA_API_KEY},
        ])
    
    # Возможные endpoints для проверки
    endpoints_to_check = [
        # API info
        ("/", "GET", "Главная страница API"),
        ("/api", "GET", "API информация"),
        ("/v1", "GET", "API v1"),
        ("/v2", "GET", "API v2"),
        ("/docs", "GET", "Документация"),
        ("/health", "GET", "Health check"),
        
        # Video generation
        ("/v1/video/generate", "POST", "Генерация видео v1"),
        ("/v2/video/generate", "POST", "Генерация видео v2"),
        ("/video/generate", "POST", "Генерация видео"),
        ("/generate", "POST", "Генерация"),
        
        # Upload
        ("/v1/upload", "POST", "Загрузка файлов v1"),
        ("/v2/upload", "POST", "Загрузка файлов v2"),
        ("/upload", "POST", "Загрузка файлов"),
        
        # Characters/Avatars
        ("/v1/characters", "GET", "Список персонажей v1"),
        ("/v2/characters", "GET", "Список персонажей v2"),
        ("/characters", "GET", "Список персонажей"),
    ]
    
    found_endpoints = []
    
    for endpoint_path, method, description in endpoints_to_check:
        full_url = base_url.rstrip('/') + endpoint_path
        
        for headers in headers_variants:
            auth_type = "без авторизации" if not headers else list(headers.keys())[0]
            print(f"   {description}: {endpoint_path} ({method}, {auth_type})...", end=" ")
            
            # Для POST запросов используем тестовый payload
            data = None
            if method == "POST":
                data = {
                    "test": True,
                    "image_url": "https://example.com/test.jpg",
                    "audio_url": "https://example.com/test.mp3"
                }
            
            result = check_endpoint(full_url, method=method, headers=headers, data=data, timeout=5)
            
            if result["status"] == 200:
                print(f"✅ Работает! (HTTP 200)")
                found_endpoints.append({
                    "url": full_url,
                    "method": method,
                    "headers": headers,
                    "status": 200,
                    "response": result.get("json", result["response"])
                })
                break  # Нашли рабочий вариант, не пробуем другие headers
            elif result["status"] == 401:
                print(f"⚠️  Требуется авторизация (HTTP 401)")
                found_endpoints.append({
                    "url": full_url,
                    "method": method,
                    "headers": headers,
                    "status": 401,
                    "note": "Endpoint существует, но требует правильную авторизацию"
                })
                break
            elif result["status"] == 400:
                print(f"⚠️  Bad Request (HTTP 400) - endpoint существует!")
                found_endpoints.append({
                    "url": full_url,
                    "method": method,
                    "headers": headers,
                    "status": 400,
                    "response": result.get("json", result["response"]),
                    "note": "Endpoint существует, но нужен правильный payload"
                })
                break
            elif result["status"] == 404:
                print(f"❌ Not Found (404)")
            elif result["status"]:
                print(f"⚠️  HTTP {result['status']}")
                if result["status"] < 500:
                    found_endpoints.append({
                        "url": full_url,
                        "method": method,
                        "headers": headers,
                        "status": result["status"],
                        "response": result.get("json", result["response"])
                    })
            else:
                print(f"❌ {result.get('error', 'Недоступен')}")
    
    # Шаг 3: Проверка документации и анализ содержимого
    print("\n🔍 Шаг 3: Поиск и анализ документации...")
    print("-" * 70)
    
    doc_urls = [
        f"{base_url}/docs",
        f"{base_url}/api-docs",
        "https://docs.hedra-ai.com",
        "https://hedra-ai.com/docs",
        "https://hedra.com/docs",
    ]
    
    docs_found = []
    for doc_url in doc_urls:
        print(f"   Проверяем: {doc_url}...", end=" ")
        result = check_endpoint(doc_url, timeout=5)
        if result["status"] == 200:
            print(f"✅ Найдена документация!")
            docs_found.append({
                "url": doc_url,
                "content": result["response"],
                "is_html": "<html" in result["response"].lower() or "<!DOCTYPE" in result["response"]
            })
        else:
            print(f"❌")
    
    # Анализ документации
    if docs_found:
        print("\n   📄 Анализ содержимого документации...")
        for doc in docs_found:
            content_lower = doc["content"].lower()
            if "api" in content_lower or "endpoint" in content_lower or "rest" in content_lower:
                print(f"      ✅ Похоже на API документацию")
            if "graphql" in content_lower:
                print(f"      ⚠️  Обнаружен GraphQL - возможно API использует GraphQL")
            if "authentication" in content_lower or "auth" in content_lower or "bearer" in content_lower:
                print(f"      ✅ Упоминается авторизация")
            if "video" in content_lower or "generate" in content_lower:
                print(f"      ✅ Упоминается генерация видео")
    
    # Итоги и интерпретация для задачи пользователя
    print("\n" + "=" * 70)
    print("РЕЗУЛЬТАТЫ ПРОВЕРКИ")
    print("=" * 70)
    print()
    
    # Анализ для задачи: генерация видео из фото и аудио
    print("📋 ИНТЕРПРЕТАЦИЯ ДЛЯ ВАШЕЙ ЗАДАЧИ:")
    print("   Задача: Генерация видео из фото + аудио через API")
    print("-" * 70)
    
    api_available = False
    direct_generation_possible = False
    
    if found_endpoints:
        # Проверяем, есть ли endpoints для генерации видео
        video_endpoints = [ep for ep in found_endpoints if "video" in ep["url"].lower() or "generate" in ep["url"].lower()]
        if video_endpoints:
            print("✅ Найдены endpoints для генерации видео!")
            direct_generation_possible = True
            api_available = True
        else:
            # Проверяем другие endpoints
            if any(ep["status"] in [200, 400, 401] for ep in found_endpoints):
                print("⚠️  API доступен, но endpoints для генерации видео не найдены")
                print("   Возможно:")
                print("   - API использует другую структуру (GraphQL, WebSocket)")
                print("   - Требуется специальная регистрация/доступ")
                print("   - API доступен только для корпоративных клиентов")
                api_available = True
    
    if docs_found:
        print("✅ Найдена документация API")
        print("   💡 Рекомендация: Откройте документацию в браузере")
        for doc in docs_found:
            print(f"      {doc['url']}")
        api_available = True
    
    print()
    print("🎯 ВЫВОД ДЛЯ ВАШЕЙ ЗАДАЧИ:")
    print("-" * 70)
    
    if direct_generation_possible:
        print("✅ Hedra API ПОДХОДИТ для вашей задачи!")
        print("   - Можно генерировать видео из фото и аудио")
        print("   - API доступен")
        print("   - Следующий шаг: изучить документацию и адаптировать hedra_generate.py")
    elif api_available:
        print("⚠️  Hedra API ЧАСТИЧНО ПОДХОДИТ")
        print("   - API существует, но структура неясна")
        print("   - Нужно:")
        print("     1. Изучить документацию: https://api.hedra.com/docs")
        print("     2. Проверить, требуется ли регистрация")
        print("     3. Узнать правильную структуру запросов")
        print("   - Альтернатива: Используйте D-ID (проверенный API)")
    else:
        print("❌ Hedra API НЕ ПОДХОДИТ для вашей задачи")
        print("   - Публичный REST API не найден")
        print("   - Невозможно напрямую генерировать видео через API")
        print("   - Рекомендация: Используйте D-ID")
        print("      • Проверенный API")
        print("      • Прямая генерация из фото и аудио")
        print("      • Хорошая документация")
    
    print()
    print("=" * 70)
    print()
    
    if found_endpoints:
        print(f"✅ Найдено {len(found_endpoints)} потенциальных endpoints:")
        print()
        for ep in found_endpoints:
            print(f"📍 {ep['url']}")
            print(f"   Method: {ep['method']}")
            print(f"   Status: {ep['status']}")
            if "note" in ep:
                print(f"   💡 {ep['note']}")
            if "response" in ep and ep["response"]:
                if isinstance(ep["response"], dict):
                    print(f"   Response keys: {list(ep['response'].keys())[:5]}")
                else:
                    print(f"   Response: {str(ep['response'])[:100]}")
            print()
        
        # Сохраняем результаты
        with open("hedra_api_check_results.json", "w", encoding="utf-8") as f:
            json.dump({
                "base_url": base_url,
                "found_endpoints": found_endpoints,
                "api_key_provided": bool(HEDRA_API_KEY)
            }, f, indent=2, ensure_ascii=False)
        
        print("💾 Результаты сохранены в hedra_api_check_results.json")
        
    else:
        print("❌ API endpoints не найдены")
        print()
        print("💡 Возможные причины:")
        print("   1. Hedra не предоставляет публичный REST API")
        print("   2. API доступен только через веб-интерфейс")
        print("   3. API требует специальной регистрации/доступа")
        print("   4. API находится по другому адресу")
        print()
        print("💡 Рекомендации:")
        print("   1. Проверьте официальный сайт: https://www.hedra-ai.com")
        print("   2. Свяжитесь с поддержкой Hedra")
        print("   3. Проверьте, есть ли раздел 'API' или 'Developers' на сайте")
        print("   4. Рассмотрите использование D-ID как альтернативу")
    
    print()
    print("=" * 70)


def main():
    print("🔍 Проверка доступности Hedra API...")
    print()
    
    if HEDRA_API_KEY:
        print(f"✅ API ключ найден: {HEDRA_API_KEY[:20]}...")
    else:
        print("⚠️  API ключ не найден")
        print("   Установите HEDRA_API_KEY в переменных окружения")
        print("   или в config/.env для проверки с авторизацией")
        print()
    
    check_hedra_api()


if __name__ == "__main__":
    main()

