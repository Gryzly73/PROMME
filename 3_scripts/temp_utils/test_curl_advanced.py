"""
Продвинутый тест API с различными вариантами заголовков

Пробует разные комбинации заголовков для обхода Cloudflare
"""
import os
import sys
import requests
import json
from pathlib import Path
from dotenv import load_dotenv

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Загружаем .env
env_path = Path(__file__).parent / "config" / ".env"
load_dotenv(env_path)

def test_with_headers(headers_variant, name):
    """Тестирует API с определенным набором заголовков"""
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        return None
    
    url = "https://api.elevenlabs.io/v1/voices"
    
    # Добавляем API ключ ко всем вариантам
    headers = headers_variant.copy()
    headers["xi-api-key"] = api_key
    
    try:
        response = requests.get(url, headers=headers, timeout=30, allow_redirects=True)
        return {
            "name": name,
            "status": response.status_code,
            "url": response.url,
            "redirected": len(response.history) > 0,
            "is_cloudflare": "challenge" in response.text.lower() or "Just a moment" in response.text,
            "content_type": response.headers.get("Content-Type", ""),
            "success": response.status_code == 200
        }
    except Exception as e:
        return {
            "name": name,
            "error": str(e),
            "success": False
        }

def main():
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        print("❌ ELEVENLABS_API_KEY не найден")
        return
    
    print("="*70)
    print("ПРОДВИНУТЫЙ ТЕСТ API С РАЗЛИЧНЫМИ ЗАГОЛОВКАМИ")
    print("="*70)
    print()
    print(f"API Key: {api_key[:20]}...{api_key[-5:]}")
    print()
    
    # Различные варианты заголовков
    variants = [
        {
            "name": "1. Минимальные (curl)",
            "headers": {
                "Accept": "application/json"
            }
        },
        {
            "name": "2. С User-Agent",
            "headers": {
                "Accept": "application/json",
                "User-Agent": "curl/7.68.0"
            }
        },
        {
            "name": "3. Браузер Chrome",
            "headers": {
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept-Language": "en-US,en;q=0.9"
            }
        },
        {
            "name": "4. Полный браузер",
            "headers": {
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept-Language": "en-US,en;q=0.9",
                "Accept-Encoding": "gzip, deflate, br",
                "Connection": "keep-alive",
                "Referer": "https://elevenlabs.io/",
                "Origin": "https://elevenlabs.io"
            }
        },
        {
            "name": "5. С Cookie (если есть)",
            "headers": {
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Cookie": ""  # Можно добавить реальные cookies из браузера
            }
        }
    ]
    
    results = []
    for variant in variants:
        print(f"Тестирую: {variant['name']}...", end=" ")
        result = test_with_headers(variant["headers"], variant["name"])
        results.append(result)
        
        if result.get("success"):
            print("✅ УСПЕХ!")
        elif result.get("error"):
            print(f"❌ Ошибка: {result['error']}")
        else:
            status = result.get("status", "?")
            cf = " (Cloudflare)" if result.get("is_cloudflare") else ""
            print(f"❌ Status {status}{cf}")
    
    print()
    print("="*70)
    print("РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ")
    print("="*70)
    print()
    
    for result in results:
        name = result.get("name", "Unknown")
        if result.get("success"):
            print(f"✅ {name}: УСПЕХ (Status {result['status']})")
        else:
            status = result.get("status", "Error")
            error = result.get("error", "")
            cf = " [Cloudflare]" if result.get("is_cloudflare") else ""
            print(f"❌ {name}: Status {status}{cf}")
            if error:
                print(f"   Ошибка: {error}")
            if result.get("redirected"):
                print(f"   Перенаправлен на: {result.get('url', 'N/A')}")
    
    print()
    print("="*70)
    print("ВЫВОДЫ")
    print("="*70)
    
    success_count = sum(1 for r in results if r.get("success"))
    if success_count > 0:
        print(f"✅ Найдено {success_count} рабочих варианта(ов)")
        print("   Используйте этот вариант заголовков в вашем коде")
    else:
        print("❌ Ни один вариант не сработал")
        print()
        print("💡 Рекомендации:")
        print("   1. Проблема не в заголовках, а в API ключе или доступе")
        print("   2. Проверьте ключ на https://elevenlabs.io/app/settings/api-keys")
        print("   3. Возможно, требуется верификация аккаунта")
        print("   4. Попробуйте использовать веб-интерфейс для работы с API")
        print("   5. Свяжитесь с поддержкой ElevenLabs")

if __name__ == "__main__":
    main()

