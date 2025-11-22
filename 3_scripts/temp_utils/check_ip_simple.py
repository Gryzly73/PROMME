"""
Простая проверка IP адреса и региона

Быстрая проверка вашего IP и геолокации
"""
import requests
import sys

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def check_ip():
    """Простая проверка IP и геолокации"""
    print("="*70)
    print("ПРОВЕРКА IP АДРЕСА И РЕГИОНА")
    print("="*70)
    print()
    
    # Список сервисов для проверки (пробуем по очереди)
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

if __name__ == "__main__":
    check_ip()
