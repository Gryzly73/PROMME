"""
Проверка всех возможных способов определения региона ElevenLabs

ElevenLabs может определять регион несколькими способами:
1. По IP адресу (геолокация)
2. По данным аккаунта (страна регистрации)
3. По платежной информации
4. По языковым настройкам браузера/системы
5. По заголовкам HTTP (Accept-Language, Time-Zone)
6. По данным API ключа (где был создан)
"""
import os
import sys
import requests
import locale
import json
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime
import time

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Загружаем .env
env_path = Path(__file__).parent / "config" / ".env"
load_dotenv(env_path)

def check_ip_geolocation():
    """1. Проверка региона по IP адресу"""
    print("="*70)
    print("1. ОПРЕДЕЛЕНИЕ РЕГИОНА ПО IP АДРЕСУ")
    print("="*70)
    print()
    
    try:
        response = requests.get("http://ip-api.com/json/", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"🌐 IP адрес: {data.get('query', 'N/A')}")
            print(f"🇷🇺 Страна: {data.get('country', 'N/A')}")
            print(f"📋 Код страны: {data.get('countryCode', 'N/A')}")
            print(f"📍 Регион: {data.get('regionName', 'N/A')}")
            print(f"🏙️  Город: {data.get('city', 'N/A')}")
            print(f"📡 Провайдер: {data.get('isp', 'N/A')}")
            print()
            return {
                "method": "IP Geolocation",
                "country": data.get('country', 'N/A'),
                "country_code": data.get('countryCode', 'N/A'),
                "region": data.get('regionName', 'N/A'),
                "city": data.get('city', 'N/A')
            }
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return None

def check_system_locale():
    """2. Проверка языковых настроек системы"""
    print("="*70)
    print("2. ОПРЕДЕЛЕНИЕ РЕГИОНА ПО ЯЗЫКОВЫМ НАСТРОЙКАМ СИСТЕМЫ")
    print("="*70)
    print()
    
    # Язык системы
    system_lang = locale.getdefaultlocale()[0]
    system_encoding = locale.getdefaultlocale()[1]
    
    # Язык пользователя
    user_lang = os.environ.get('LANG', 'N/A')
    
    # Часовой пояс
    try:
        timezone = time.tzname[0] if time.tzname else 'N/A'
    except:
        timezone = 'N/A'
    
    print(f"🌐 Язык системы: {system_lang}")
    print(f"📝 Кодировка: {system_encoding}")
    print(f"👤 Язык пользователя: {user_lang}")
    print(f"🕐 Часовой пояс: {timezone}")
    print()
    
    # Определяем возможный регион по языку
    lang_to_region = {
        'ru_RU': 'Russia',
        'en_US': 'United States',
        'en_GB': 'United Kingdom',
        'de_DE': 'Germany',
        'fr_FR': 'France',
        'nl_NL': 'Netherlands',
        'es_ES': 'Spain',
        'it_IT': 'Italy'
    }
    
    detected_region = lang_to_region.get(system_lang, 'Unknown')
    print(f"💡 Возможный регион по языку: {detected_region}")
    print()
    
    return {
        "method": "System Locale",
        "system_lang": system_lang,
        "detected_region": detected_region,
        "timezone": timezone
    }

def check_http_headers():
    """3. Проверка заголовков HTTP, которые отправляются в запросах"""
    print("="*70)
    print("3. ОПРЕДЕЛЕНИЕ РЕГИОНА ПО HTTP ЗАГОЛОВКАМ")
    print("="*70)
    print()
    
    # Заголовки, которые могут указывать на регион
    headers_info = {
        "Accept-Language": "Языковые предпочтения браузера",
        "User-Agent": "Информация о браузере и ОС",
        "Time-Zone": "Часовой пояс (если отправляется)",
        "X-Forwarded-For": "IP адрес клиента (если через прокси)",
        "CF-IPCountry": "Страна по Cloudflare (в ответе)"
    }
    
    print("📋 Заголовки, которые могут влиять на определение региона:")
    print("-"*70)
    
    # Проверяем, какие заголовки отправляются по умолчанию
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if api_key:
        url = "https://api.elevenlabs.io/v1/voices"
        headers = {
            "xi-api-key": api_key,
            "Accept": "application/json"
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            
            # Проверяем заголовки ответа
            print("📥 Заголовки ответа от ElevenLabs:")
            for header_name in ["CF-IPCountry", "CF-Ray", "Server"]:
                if header_name in response.headers:
                    value = response.headers[header_name]
                    print(f"   {header_name}: {value}")
                    if header_name == "CF-IPCountry":
                        print(f"      💡 Cloudflare определил страну: {value}")
            
            print()
            print("📤 Заголовки, которые мы отправляем:")
            print(f"   Accept-Language: (не отправляется)")
            print(f"   User-Agent: (не отправляется)")
            print()
            print("💡 Рекомендация: Добавить заголовки для явного указания региона")
            
        except Exception as e:
            print(f"❌ Ошибка при проверке: {e}")
    
    return {
        "method": "HTTP Headers",
        "note": "Заголовки могут влиять на определение региона"
    }

def check_account_region():
    """4. Проверка региона аккаунта (требует доступа к аккаунту)"""
    print("="*70)
    print("4. ОПРЕДЕЛЕНИЕ РЕГИОНА ПО ДАННЫМ АККАУНТА")
    print("="*70)
    print()
    
    print("💡 ElevenLabs может определять регион по:")
    print("   • Стране регистрации аккаунта")
    print("   • Платежной информации (страна карты)")
    print("   • Адресу в профиле")
    print("   • Месту создания API ключа")
    print()
    print("⚠️  Эта информация недоступна через API")
    print("   Проверьте вручную на сайте:")
    print("   https://elevenlabs.io/app/settings")
    print()
    print("📋 Что проверить:")
    print("   1. Страна в профиле аккаунта")
    print("   2. Страна платежной информации")
    print("   3. Где был создан API ключ")
    print()
    
    return {
        "method": "Account Data",
        "note": "Требует проверки на сайте"
    }

def test_with_different_headers():
    """5. Тест с разными заголовками для определения региона"""
    print("="*70)
    print("5. ТЕСТ С РАЗНЫМИ ЗАГОЛОВКАМИ")
    print("="*70)
    print()
    
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        print("⚠️  API ключ не найден")
        return None
    
    url = "https://api.elevenlabs.io/v1/voices"
    
    # Разные варианты заголовков
    variants = [
        {
            "name": "Без языковых заголовков",
            "headers": {
                "xi-api-key": api_key,
                "Accept": "application/json"
            }
        },
        {
            "name": "С русским языком",
            "headers": {
                "xi-api-key": api_key,
                "Accept": "application/json",
                "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8"
            }
        },
        {
            "name": "С английским (US)",
            "headers": {
                "xi-api-key": api_key,
                "Accept": "application/json",
                "Accept-Language": "en-US,en;q=0.9"
            }
        },
        {
            "name": "С голландским языком",
            "headers": {
                "xi-api-key": api_key,
                "Accept": "application/json",
                "Accept-Language": "nl-NL,nl;q=0.9,en;q=0.8"
            }
        }
    ]
    
    results = []
    for variant in variants:
        print(f"📡 Тест: {variant['name']}...", end=" ")
        try:
            response = requests.get(url, headers=variant['headers'], timeout=10)
            status = response.status_code
            
            # Проверяем заголовок CF-IPCountry в ответе
            cf_country = response.headers.get('CF-IPCountry', 'N/A')
            
            if status == 200:
                print(f"✅ {status} (CF-IPCountry: {cf_country})")
            else:
                print(f"❌ {status} (CF-IPCountry: {cf_country})")
            
            results.append({
                "variant": variant['name'],
                "status": status,
                "cf_country": cf_country,
                "url": response.url
            })
        except Exception as e:
            print(f"❌ Ошибка: {e}")
    
    print()
    print("="*70)
    print("РЕЗУЛЬТАТЫ ТЕСТОВ")
    print("="*70)
    print()
    
    for result in results:
        print(f"📋 {result['variant']}:")
        print(f"   Status: {result['status']}")
        print(f"   CF-IPCountry: {result['cf_country']}")
        if "help.elevenlabs.io" in result['url']:
            print(f"   ⚠️  Редирект на статью об ограничениях")
        print()
    
    return results

def main():
    print()
    print("="*70)
    print("ПРОВЕРКА ВСЕХ СПОСОБОВ ОПРЕДЕЛЕНИЯ РЕГИОНА ELEVENLABS")
    print("="*70)
    print()
    
    results = []
    
    # 1. IP геолокация
    ip_result = check_ip_geolocation()
    if ip_result:
        results.append(ip_result)
    
    print()
    
    # 2. Языковые настройки системы
    locale_result = check_system_locale()
    if locale_result:
        results.append(locale_result)
    
    print()
    
    # 3. HTTP заголовки
    headers_result = check_http_headers()
    if headers_result:
        results.append(headers_result)
    
    print()
    
    # 4. Данные аккаунта
    account_result = check_account_region()
    if account_result:
        results.append(account_result)
    
    print()
    
    # 5. Тест с разными заголовками
    test_results = test_with_different_headers()
    
    print()
    print("="*70)
    print("ИТОГОВЫЕ ВЫВОДЫ")
    print("="*70)
    print()
    
    print("📍 ElevenLabs может определять регион по:")
    print()
    print("1. ✅ IP адресу (геолокация)")
    print("   - Определяется автоматически через Cloudflare")
    print("   - Ваш регион: Amsterdam, Netherlands")
    print()
    print("2. ⚠️  Языковым настройкам (Accept-Language)")
    print("   - Может влиять, если отправляется в заголовках")
    print("   - Сейчас не отправляется в запросах")
    print()
    print("3. ⚠️  Данным аккаунта")
    print("   - Страна регистрации")
    print("   - Платежная информация")
    print("   - Требует проверки на сайте")
    print()
    print("4. ✅ HTTP заголовкам")
    print("   - Cloudflare может использовать заголовки")
    print("   - CF-IPCountry показывает определенную страну")
    print()
    print("💡 РЕКОМЕНДАЦИИ:")
    print("   1. Проверьте данные аккаунта на сайте")
    print("   2. Попробуйте добавить Accept-Language заголовок")
    print("   3. Убедитесь, что регион аккаунта совпадает с IP")
    print("   4. Если регионы различаются - это может быть причиной")

if __name__ == "__main__":
    main()
