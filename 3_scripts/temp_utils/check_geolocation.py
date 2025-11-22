"""
Проверка геолокации и региона для ElevenLabs API

Проверяет:
1. Ваш IP адрес
2. Геолокацию (страна, регион, город)
3. Как ElevenLabs может видеть ваш регион
4. Возможные ограничения доступа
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

def get_ip_info():
    """Получает информацию о вашем IP адресе"""
    print("="*70)
    print("ПРОВЕРКА IP АДРЕСА И ГЕОЛОКАЦИИ")
    print("="*70)
    print()
    
    # Используем несколько сервисов для проверки
    services = [
        {
            "name": "ipapi.co",
            "url": "https://ipapi.co/json/",
            "fields": ["ip", "country_name", "country_code", "region", "city", "timezone"]
        },
        {
            "name": "ip-api.com",
            "url": "http://ip-api.com/json/",
            "fields": ["query", "country", "countryCode", "regionName", "city", "timezone"]
        },
        {
            "name": "ipify.org",
            "url": "https://api.ipify.org?format=json",
            "fields": ["ip"]
        }
    ]
    
    ip_info = {}
    
    for service in services:
        try:
            print(f"📡 Запрос к {service['name']}...")
            response = requests.get(service['url'], timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Успешно")
                
                if service['name'] == 'ipapi.co':
                    ip_info = {
                        "ip": data.get("ip", "N/A"),
                        "country": data.get("country_name", "N/A"),
                        "country_code": data.get("country_code", "N/A"),
                        "region": data.get("region", "N/A"),
                        "city": data.get("city", "N/A"),
                        "timezone": data.get("timezone", "N/A"),
                        "isp": data.get("org", "N/A")
                    }
                    break
                elif service['name'] == 'ip-api.com':
                    ip_info = {
                        "ip": data.get("query", "N/A"),
                        "country": data.get("country", "N/A"),
                        "country_code": data.get("countryCode", "N/A"),
                        "region": data.get("regionName", "N/A"),
                        "city": data.get("city", "N/A"),
                        "timezone": data.get("timezone", "N/A"),
                        "isp": data.get("isp", "N/A")
                    }
                    break
                    
        except Exception as e:
            print(f"   ❌ Ошибка: {e}")
            continue
    
    if ip_info:
        print()
        print("="*70)
        print("ВАША ГЕОЛОКАЦИЯ")
        print("="*70)
        print()
        print(f"🌐 IP адрес: {ip_info.get('ip', 'N/A')}")
        print(f"🇷🇺 Страна: {ip_info.get('country', 'N/A')}")
        print(f"📋 Код страны: {ip_info.get('country_code', 'N/A')}")
        print(f"📍 Регион: {ip_info.get('region', 'N/A')}")
        print(f"🏙️  Город: {ip_info.get('city', 'N/A')}")
        print(f"🕐 Часовой пояс: {ip_info.get('timezone', 'N/A')}")
        print(f"📡 Провайдер: {ip_info.get('isp', 'N/A')}")
        print()
        return ip_info
    else:
        print("❌ Не удалось получить информацию о геолокации")
        return None

def check_elevenlabs_detection():
    """Проверяет, как ElevenLabs видит ваш регион"""
    print("="*70)
    print("ПРОВЕРКА ОБНАРУЖЕНИЯ ELEVENLABS")
    print("="*70)
    print()
    
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        print("⚠️  ELEVENLABS_API_KEY не найден, пропускаю проверку")
        return None
    
    url = "https://api.elevenlabs.io/v1/voices"
    headers = {
        "xi-api-key": api_key,
        "Accept": "application/json"
    }
    
    print("📡 Отправка запроса к ElevenLabs API...")
    print(f"   URL: {url}")
    print()
    
    try:
        response = requests.get(url, headers=headers, timeout=30, allow_redirects=True)
        
        print(f"📥 Ответ от ElevenLabs:")
        print(f"   Status Code: {response.status_code}")
        print(f"   Final URL: {response.url}")
        print()
        
        # Анализируем заголовки ответа
        print("📋 Заголовки ответа (могут содержать информацию о регионе):")
        print("-"*70)
        relevant_headers = [
            "CF-IPCountry",  # Cloudflare определяет страну
            "X-Country-Code",
            "X-Region",
            "CF-Ray",  # Cloudflare ray ID
            "Server",
            "Location"
        ]
        
        found_headers = False
        for header in relevant_headers:
            if header in response.headers:
                print(f"   {header}: {response.headers[header]}")
                found_headers = True
        
        if not found_headers:
            print("   (Релевантные заголовки не найдены)")
        
        print()
        
        # Проверяем редирект
        if "help.elevenlabs.io" in response.url:
            print("⚠️  Обнаружен редирект на страницу помощи")
            print("   Это может указывать на географические ограничения")
            
            if "restrict-access" in response.url or "countries" in response.url:
                print()
                print("🔗 URL статьи об ограничениях:")
                print(f"   {response.url}")
                print()
                print("💡 Это статья о географических ограничениях доступа")
        
        return {
            "status": response.status_code,
            "url": response.url,
            "headers": dict(response.headers),
            "redirected": len(response.history) > 0
        }
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return None

def check_restrictions(ip_info):
    """Проверяет возможные ограничения для вашего региона"""
    print("="*70)
    print("АНАЛИЗ ВОЗМОЖНЫХ ОГРАНИЧЕНИЙ")
    print("="*70)
    print()
    
    if not ip_info:
        print("⚠️  Нет информации о геолокации для анализа")
        return
    
    country_code = ip_info.get("country_code", "").upper()
    country = ip_info.get("country", "")
    
    # Известные ограниченные регионы (обновляйте по необходимости)
    # Это примерный список, точную информацию смотрите в статье ElevenLabs
    restricted_regions = [
        # Добавьте коды стран, если знаете о ограничениях
    ]
    
    print(f"🌍 Ваш регион: {country} ({country_code})")
    print()
    
    if country_code in restricted_regions:
        print("❌ ВНИМАНИЕ: Ваш регион может быть в списке ограничений")
        print("   Рекомендуется проверить статью ElevenLabs об ограничениях")
    else:
        print("✅ Ваш регион не в известном списке ограничений")
        print("   (Но это не гарантирует доступ - проверьте статью)")
    
    print()
    print("💡 Рекомендации:")
    print("   1. Прочитайте статью о географических ограничениях:")
    print("      https://help.elevenlabs.io/hc/en-us/articles/22497891312401-Do-you-restrict-access-to-the-service-and-platform-for-any-specific-countries-add")
    print("   2. Проверьте, не находится ли ваша страна в списке ограничений")
    print("   3. Если да - используйте VPN или свяжитесь с поддержкой")
    print("   4. Проверьте, что ваш API ключ активен и имеет нужные права")

def main():
    print()
    
    # 1. Проверка геолокации
    ip_info = get_ip_info()
    
    print()
    
    # 2. Проверка обнаружения ElevenLabs
    elevenlabs_info = check_elevenlabs_detection()
    
    print()
    
    # 3. Анализ ограничений
    check_restrictions(ip_info)
    
    print()
    print("="*70)
    print("ИТОГОВАЯ ИНФОРМАЦИЯ")
    print("="*70)
    print()
    
    if ip_info:
        print(f"📍 Ваше местоположение: {ip_info.get('city', 'N/A')}, {ip_info.get('country', 'N/A')}")
        print(f"🌐 IP адрес: {ip_info.get('ip', 'N/A')}")
    
    if elevenlabs_info:
        if elevenlabs_info['status'] == 403:
            print("❌ ElevenLabs возвращает 403 Forbidden")
            print("   Возможные причины:")
            print("   - Географические ограничения")
            print("   - IP адрес заблокирован")
            print("   - API ключ не имеет доступа")
        elif elevenlabs_info['status'] == 200:
            print("✅ ElevenLabs API доступен")
        else:
            print(f"⚠️  ElevenLabs вернул статус {elevenlabs_info['status']}")
    
    print()
    print("💡 Следующие шаги:")
    print("   1. Сравните ваш регион с информацией в статье об ограничениях")
    print("   2. Если ваш регион ограничен - используйте VPN")
    print("   3. Проверьте API ключ на сайте ElevenLabs")
    print("   4. Свяжитесь с поддержкой, если проблема сохраняется")

if __name__ == "__main__":
    main()

