"""
Проверка сетевых параметров и доступности API

Проверяет:
1. IP адрес и геолокацию
2. Доступность ElevenLabs API через различные методы
3. Редиректы и Cloudflare блокировки

Использование:
    python utils/network/check_network.py --ip          # только IP/геолокация
    python utils/network/check_network.py --api        # только тест API
    python utils/network/check_network.py --curl       # curl-подобный тест
    python utils/network/check_network.py              # все проверки
"""
import os
import sys
import requests
import argparse
from pathlib import Path
from dotenv import load_dotenv

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Загружаем .env
env_path = Path(__file__).parent.parent.parent / "config" / ".env"
load_dotenv(env_path)


def check_ip_geolocation():
    """Проверяет IP адрес и геолокацию"""
    print("="*70)
    print("ПРОВЕРКА IP АДРЕСА И ГЕОЛОКАЦИИ")
    print("="*70)
    print()
    
    # Список сервисов для проверки
    services = [
        {
            "name": "ip-api.com",
            "url": "http://ip-api.com/json/",
            "parse": lambda d: {
                "ip": d.get("query", "N/A"),
                "country": d.get("country", "N/A"),
                "country_code": d.get("countryCode", "N/A"),
                "region": d.get("regionName", "N/A"),
                "city": d.get("city", "N/A"),
                "timezone": d.get("timezone", "N/A"),
                "isp": d.get("isp", "N/A")
            }
        },
        {
            "name": "ipapi.co",
            "url": "https://ipapi.co/json/",
            "parse": lambda d: {
                "ip": d.get("ip", "N/A"),
                "country": d.get("country_name", "N/A"),
                "country_code": d.get("country_code", "N/A"),
                "region": d.get("region", "N/A"),
                "city": d.get("city", "N/A"),
                "timezone": d.get("timezone", "N/A"),
                "isp": d.get("org", "N/A")
            }
        }
    ]
    
    data = None
    
    for service in services:
        try:
            print(f"📡 Попытка через {service['name']}...")
            response = requests.get(service['url'], timeout=10)
            
            if response.status_code == 200:
                json_data = response.json()
                data = service['parse'](json_data)
                print(f"   ✅ Успешно получены данные")
                break
            elif response.status_code == 429:
                print(f"   ⚠️  Превышен лимит запросов, пробую другой сервис...")
                continue
            else:
                print(f"   ❌ Ошибка {response.status_code}, пробую другой сервис...")
                continue
                
        except Exception as e:
            print(f"   ❌ Ошибка: {e}, пробую другой сервис...")
            continue
    
    if data:
        print()
        print("="*70)
        print("ВАША ГЕОЛОКАЦИЯ")
        print("="*70)
        print()
        print(f"🌐 IP адрес: {data.get('ip', 'N/A')}")
        print(f"🇷🇺 Страна: {data.get('country', 'N/A')}")
        print(f"📋 Код страны: {data.get('country_code', 'N/A')}")
        print(f"📍 Регион: {data.get('region', 'N/A')}")
        print(f"🏙️  Город: {data.get('city', 'N/A')}")
        print(f"🕐 Часовой пояс: {data.get('timezone', 'N/A')}")
        print(f"📡 Провайдер: {data.get('isp', 'N/A')}")
        print()
        
        country_code = data.get('country_code', '').upper()
        country_name = data.get('country', 'N/A')
        
        print("="*70)
        print("ПРОВЕРКА ОГРАНИЧЕНИЙ")
        print("="*70)
        print()
        print(f"📍 Ваш регион: {country_name} ({country_code})")
        print()
        print("💡 Проверьте, не находится ли ваша страна в списке ограничений:")
        print("   https://help.elevenlabs.io/hc/en-us/articles/22497891312401-Do-you-restrict-access-to-the-service-and-platform-for-any-specific-countries-add")
        print()
        
        return data
    else:
        print("❌ Не удалось получить информацию о геолокации")
        print("   Попробуйте позже или используйте VPN")
        return None


def test_curl_api():
    """Тестирует API через curl-подобный запрос"""
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    
    if not api_key:
        print("❌ ELEVENLABS_API_KEY не найден в переменных окружения")
        print("   Проверьте файл config/.env")
        return False
    
    print("="*70)
    print("ТЕСТ API ЧЕРЕЗ CURL-ПОДОБНЫЙ ЗАПРОС")
    print("="*70)
    print()
    print("Эквивалент команды:")
    print('curl -X GET "https://api.elevenlabs.io/v1/voices" \\')
    print(f'  -H "xi-api-key: {api_key[:20]}...{api_key[-5:]}" \\')
    print('  -H "Accept: application/json"')
    print()
    print("-"*70)
    print()
    
    url = "https://api.elevenlabs.io/v1/voices"
    
    # Базовые заголовки (как в curl)
    headers_basic = {
        "xi-api-key": api_key,
        "Accept": "application/json"
    }
    
    # Расширенные заголовки (имитация браузера)
    headers_browser = {
        "xi-api-key": api_key,
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Referer": "https://elevenlabs.io/",
        "Origin": "https://elevenlabs.io"
    }
    
    print("Вариант 1: Базовые заголовки (как в curl команде)")
    print("-"*70)
    headers = headers_basic
    
    print(f"📡 Отправка GET запроса:")
    print(f"   URL: {url}")
    print(f"   Headers:")
    print(f"     xi-api-key: {api_key[:15]}...{api_key[-5:]}")
    print(f"     Accept: application/json")
    print()
    
    try:
        response = requests.get(url, headers=headers, timeout=30, allow_redirects=True)
        
        print(f"📥 Получен ответ:")
        print(f"   Status Code: {response.status_code}")
        print(f"   Status: {response.reason}")
        print(f"   Final URL: {response.url}")
        print()
        
        # Если получили 403, пробуем с браузерными заголовками
        if response.status_code == 403 and "challenge" in response.text.lower():
            print("="*70)
            print("⚠️  Обнаружен Cloudflare Challenge")
            print("="*70)
            print("Пробую с браузерными заголовками...")
            print()
            print("Вариант 2: Браузерные заголовки (обход Cloudflare)")
            print("-"*70)
            headers = headers_browser
            response = requests.get(url, headers=headers, timeout=30, allow_redirects=True)
            print(f"📥 Получен ответ:")
            print(f"   Status Code: {response.status_code}")
            print(f"   Status: {response.reason}")
            print(f"   Final URL: {response.url}")
            print()
        
        if response.status_code == 200:
            print("="*70)
            print("✅ УСПЕХ! API работает корректно")
            print("="*70)
            print()
            
            try:
                data = response.json()
                voices = data.get("voices", [])
                print(f"📊 Получено голосов: {len(voices)}")
                return True
            except:
                print("⚠️  Ответ не является валидным JSON")
                return False
                
        elif response.status_code == 401:
            print("="*70)
            print("❌ ОШИБКА 401: Неавторизован")
            print("="*70)
            print("   API ключ неверный или истек срок действия")
            return False
            
        elif response.status_code == 403:
            print("="*70)
            print("❌ ОШИБКА 403: Доступ запрещен")
            print("="*70)
            
            is_cloudflare = (
                "help.elevenlabs.io" in response.url or 
                "challenge" in response.text.lower() or
                "Just a moment" in response.text
            )
            
            if is_cloudflare:
                print("   ⚠️  Запрос заблокирован Cloudflare")
                print("   Возможные причины:")
                print("   - IP адрес заблокирован или требует верификации")
                print("   - Cloudflare требует JavaScript для проверки браузера")
                print("   - Географические ограничения")
            
            return False
            
        else:
            print(f"❌ ОШИБКА {response.status_code}: {response.reason}")
            return False
            
    except Exception as e:
        print(f"❌ НЕОЖИДАННАЯ ОШИБКА: {e}")
        return False


def test_advanced_headers():
    """Тестирует API с различными вариантами заголовков"""
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        print("❌ ELEVENLABS_API_KEY не найден")
        return
    
    print("="*70)
    print("ПРОДВИНУТЫЙ ТЕСТ API С РАЗЛИЧНЫМИ ЗАГОЛОВКАМИ")
    print("="*70)
    print()
    
    url = "https://api.elevenlabs.io/v1/voices"
    
    variants = [
        {
            "name": "1. Минимальные (curl)",
            "headers": {"Accept": "application/json"}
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
        }
    ]
    
    results = []
    for variant in variants:
        headers = variant["headers"].copy()
        headers["xi-api-key"] = api_key
        
        print(f"Тестирую: {variant['name']}...", end=" ")
        try:
            response = requests.get(url, headers=headers, timeout=30, allow_redirects=True)
            success = response.status_code == 200
            is_cloudflare = "challenge" in response.text.lower() or "Just a moment" in response.text
            
            if success:
                print("✅ УСПЕХ!")
            else:
                cf = " (Cloudflare)" if is_cloudflare else ""
                print(f"❌ Status {response.status_code}{cf}")
            
            results.append({
                "name": variant["name"],
                "success": success,
                "status": response.status_code,
                "is_cloudflare": is_cloudflare
            })
        except Exception as e:
            print(f"❌ Ошибка: {str(e)[:30]}")
            results.append({
                "name": variant["name"],
                "success": False,
                "error": str(e)
            })
    
    print()
    print("="*70)
    print("РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ")
    print("="*70)
    print()
    
    for result in results:
        if result.get("success"):
            print(f"✅ {result['name']}: УСПЕХ (Status {result['status']})")
        else:
            status = result.get("status", "Error")
            error = result.get("error", "")
            cf = " [Cloudflare]" if result.get("is_cloudflare") else ""
            print(f"❌ {result['name']}: Status {status}{cf}")
            if error:
                print(f"   Ошибка: {error}")
    
    success_count = sum(1 for r in results if r.get("success"))
    if success_count > 0:
        print()
        print(f"✅ Найдено {success_count} рабочих варианта(ов)")
    else:
        print()
        print("❌ Ни один вариант не сработал")
        print("💡 Проблема не в заголовках, а в API ключе или доступе")


def main():
    parser = argparse.ArgumentParser(
        description='Проверка сетевых параметров и доступности API'
    )
    parser.add_argument(
        '--ip',
        action='store_true',
        help='Только проверка IP/геолокации'
    )
    parser.add_argument(
        '--api',
        action='store_true',
        help='Только тест API'
    )
    parser.add_argument(
        '--curl',
        action='store_true',
        help='Curl-подобный тест API'
    )
    parser.add_argument(
        '--advanced',
        action='store_true',
        help='Продвинутый тест с разными заголовками'
    )
    
    args = parser.parse_args()
    
    if args.ip:
        check_ip_geolocation()
    elif args.api or args.curl:
        test_curl_api()
    elif args.advanced:
        test_advanced_headers()
    else:
        # Все проверки
        print()
        check_ip_geolocation()
        print()
        print()
        if os.environ.get("ELEVENLABS_API_KEY"):
            test_curl_api()
        else:
            print("⚠️  ELEVENLABS_API_KEY не найден, пропускаем тест API")
        print()


if __name__ == "__main__":
    main()

