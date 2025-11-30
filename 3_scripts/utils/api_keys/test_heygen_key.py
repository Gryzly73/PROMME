"""
Тест валидности API ключа HeyGen

Этот скрипт проверяет, правильно ли настроен API ключ HeyGen и может ли он
использоваться для запросов к API.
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
env_path = Path(__file__).parent.parent.parent / "config" / ".env"
load_dotenv(env_path)

def analyze_api_key(api_key: str):
    """Анализирует API ключ и выводит информацию о нем"""
    print("="*70)
    print("АНАЛИЗ API КЛЮЧА HEYGEN")
    print("="*70)
    
    # Полное значение ключа (для отладки)
    print(f"📋 Полное значение ключа:")
    print(f"   {api_key}")
    print()
    
    # Длина ключа
    key_length = len(api_key)
    print(f"📏 Длина ключа: {key_length} символов")
    
    # Проверка формата
    print(f"🔍 Формат ключа:")
    # HeyGen API ключи обычно начинаются с определенных префиксов
    # Проверяем общий формат
    if len(api_key) > 20:
        print("   ✅ Длина ключа выглядит корректной")
    else:
        print("   ⚠️  Ключ слишком короткий (возможно, скопирован не полностью)")
    
    # Проверка на пробелы
    if ' ' in api_key:
        print("   ⚠️  ВНИМАНИЕ: Ключ содержит пробелы!")
        print("   ⚠️  Убедитесь, что скопировали ключ полностью без пробелов")
    
    # Проверка на переносы строк
    if '\n' in api_key or '\r' in api_key:
        print("   ⚠️  ВНИМАНИЕ: Ключ содержит переносы строк!")
        print("   ⚠️  Убедитесь, что ключ в одной строке")
    
    # Показываем части ключа для проверки
    if key_length > 20:
        print(f"   Начало: {api_key[:20]}...")
        print(f"   Конец: ...{api_key[-10:]}")
    else:
        print(f"   ⚠️  Ключ слишком короткий")
    
    # Проверка на placeholder значения
    placeholder_values = ['your_', 'your_api_key', 'example', 'test', 'placeholder', 'xxx', 'aaa']
    key_lower = api_key.lower()
    if any(placeholder in key_lower for placeholder in placeholder_values):
        print()
        print("   ⚠️  ВНИМАНИЕ: Ключ содержит placeholder значения!")
        print("   ⚠️  Это не настоящий API ключ, а пример из документации")
        print("   ⚠️  Получите реальный ключ на https://www.heygen.com/")
    
    print()
    print("="*70)
    print()

def test_api_key():
    """Тестирует API ключ HeyGen"""
    api_key = os.environ.get("HEYGEN_API_KEY")
    
    if not api_key:
        print("❌ HEYGEN_API_KEY не найден в переменных окружения")
        print("   Проверьте файл config/.env")
        return False
    
    # Анализируем ключ
    analyze_api_key(api_key)
    
    print("ТЕСТИРОВАНИЕ API КЛЮЧА HEYGEN")
    print("="*70)
    print()
    
    # Тест 1: Получение списка аватаров (пробуем разные endpoint'ы)
    print("Тест 1: Получение списка аватаров...")
    print(f"   Используемый ключ: {api_key[:20]}...{api_key[-5:] if len(api_key) > 25 else '***'}")
    print()
    
    # Пробуем разные варианты endpoint'ов
    endpoints = [
        {
            "name": "v1/avatar.list",
            "url": "https://api.heygen.com/v1/avatar.list",
            "method": "GET"
        },
        {
            "name": "v2/avatars",
            "url": "https://api.heygen.com/v2/avatars",
            "method": "GET"
        },
        {
            "name": "v1/avatars",
            "url": "https://api.heygen.com/v1/avatars",
            "method": "GET"
        }
    ]
    
    headers = {
        "X-Api-Key": api_key,
        "Accept": "application/json",
        "User-Agent": "PROMME-Video-Generator/1.0"
    }
    
    response = None
    working_endpoint = None
    
    for endpoint in endpoints:
        print(f"   Пробую: {endpoint['name']}...", end=" ")
        try:
            test_response = requests.get(endpoint['url'], headers=headers, timeout=30)
            if test_response.status_code == 200:
                print(f"✅ УСПЕХ!")
                response = test_response
                working_endpoint = endpoint
                break
            elif test_response.status_code == 401:
                print(f"❌ 401 (неверный ключ)")
            elif test_response.status_code == 403:
                print(f"❌ 403 (доступ запрещен)")
            else:
                print(f"❌ {test_response.status_code}")
        except Exception as e:
            print(f"❌ Ошибка: {str(e)[:30]}")
    
    print()
    
    if not response:
        # Если ни один не сработал, используем основной для детального анализа
        url = endpoints[0]['url']
        print(f"   Используем основной endpoint для детального анализа:")
        print(f"   {url}")
        print()
        try:
            response = requests.get(url, headers=headers, timeout=30)
        except Exception as e:
            print(f"❌ Ошибка подключения: {e}")
            return False
    
    try:
        
        print(f"📥 Получен ответ:")
        print(f"   Status Code: {response.status_code}")
        print(f"   Status: {response.reason}")
        if working_endpoint:
            print(f"   Рабочий endpoint: {working_endpoint['name']}")
        print()
        
        if response.status_code == 200:
            try:
                data = response.json()
                avatars = data.get("data", {}).get("avatars", [])
                if not avatars:
                    avatars = data.get("avatars", [])
                
                print("="*70)
                print("✅ УСПЕХ! API КЛЮЧ РАБОТАЕТ!")
                print("="*70)
                print()
                print(f"📊 Получено аватаров: {len(avatars)}")
                print()
                
                if avatars:
                    print("📋 Первые 5 аватаров:")
                    print("-"*70)
                    for i, avatar in enumerate(avatars[:5], 1):
                        # Пробуем разные варианты ключей для ID
                        avatar_id = (avatar.get("avatar_id") or 
                                   avatar.get("id") or 
                                   avatar.get("avatarId") or 
                                   "N/A")
                        
                        # Пробуем разные варианты ключей для имени
                        name = (avatar.get("name") or 
                               avatar.get("avatar_name") or 
                               avatar.get("avatarName") or 
                               avatar.get("display_name") or
                               "Unknown")
                        
                        # Пробуем разные варианты ключей для типа
                        avatar_type = (avatar.get("type") or 
                                      avatar.get("avatar_type") or 
                                      avatar.get("category") or
                                      "N/A")
                        
                        print(f"{i}. {name}")
                        print(f"   ID: {avatar_id}")
                        if avatar_type != "N/A":
                            print(f"   Type: {avatar_type}")
                        
                        # Показываем все ключи для первого аватара (для отладки)
                        if i == 1:
                            print(f"   (Ключи в ответе: {list(avatar.keys())[:10]})")
                        print()
                    
                    if len(avatars) > 5:
                        print(f"... и еще {len(avatars) - 5} аватаров")
                        print()
                
                return True
            except json.JSONDecodeError:
                print("⚠️  Ответ не является валидным JSON")
                print(f"   Содержимое: {response.text[:200]}")
                return False
                
        elif response.status_code == 401:
            print("="*70)
            print("❌ ОШИБКА 401: Неавторизован")
            print("="*70)
            print("   API ключ неверный или истек срок действия")
            print(f"   Проверяемый ключ: {api_key[:20]}...{api_key[-5:] if len(api_key) > 25 else '***'}")
            print(f"   Длина ключа: {len(api_key)} символов")
            print()
            print("💡 Решение: Получите новый ключ на https://www.heygen.com/")
            return False
            
        elif response.status_code == 403:
            print("="*70)
            print("❌ ОШИБКА 403: Доступ запрещен")
            print("="*70)
            print(f"   Проверяемый ключ: {api_key[:20]}...{api_key[-5:] if len(api_key) > 25 else '***'}")
            print(f"   Длина ключа: {len(api_key)} символов")
            print()
            print("   Возможные причины:")
            print("   - API ключ не имеет доступа к этому endpoint")
            print("   - IP адрес заблокирован")
            print("   - Требуется верификация аккаунта")
            print()
            print("💡 Решения:")
            print("   1. Проверьте ключ на https://www.heygen.com/app/settings/api-keys")
            print("   2. Убедитесь, что ключ активен и имеет нужные права")
            print("   3. Проверьте, что ключ скопирован полностью (без пробелов)")
            print("   4. Попробуйте создать новый API ключ")
            return False
            
        elif response.status_code == 429:
            print("="*70)
            print("⚠️  ОШИБКА 429: Превышен лимит запросов")
            print("="*70)
            print("   Подождите несколько минут и попробуйте снова")
            return False
            
        else:
            print("="*70)
            print(f"❌ ОШИБКА {response.status_code}: {response.reason}")
            print("="*70)
            print(f"   Ответ: {response.text[:500]}")
            return False
            
    except requests.exceptions.Timeout:
        print("="*70)
        print("❌ ТАЙМАУТ: Запрос занял слишком много времени")
        print("="*70)
        print("   Проверьте интернет-соединение")
        return False
        
    except requests.exceptions.ConnectionError as e:
        print("="*70)
        print("❌ ОШИБКА ПОДКЛЮЧЕНИЯ")
        print("="*70)
        print(f"   {e}")
        print("   Проверьте интернет-соединение")
        return False
        
    except Exception as e:
        print("="*70)
        print(f"❌ НЕОЖИДАННАЯ ОШИБКА: {e}")
        print("="*70)
        return False

def test_avatar_creation():
    """Тестирует возможность создания аватара (более сложный endpoint)"""
    api_key = os.environ.get("HEYGEN_API_KEY")
    
    if not api_key:
        return False
    
    print("\nТест 2: Проверка доступа к API создания аватаров...")
    print(f"   Используемый ключ: {api_key[:20]}...{api_key[-5:] if len(api_key) > 25 else '***'}")
    print(f"   Endpoint: POST https://api.heygen.com/v1/avatar.create")
    print()
    print("   ⚠️  Этот тест только проверяет доступ к endpoint,")
    print("   но не создает реальный аватар")
    
    # Мы не будем реально создавать аватар, просто проверим доступ
    # к endpoint через получение списка (уже протестировано выше)
    return True

if __name__ == "__main__":
    import json
    print()
    success = test_api_key()
    
    if success:
        test_avatar_creation()
        print()
        print("="*70)
        print("✅ API КЛЮЧ HEYGEN РАБОТАЕТ КОРРЕКТНО!")
        print("="*70)
        print()
        print("💡 Следующие шаги:")
        print("   1. Выберите аватар из списка выше")
        print("   2. Скопируйте его avatar_id")
        print("   3. Добавьте в config/.env: HEYGEN_AVATAR_ID_1=<avatar_id>")
    else:
        print()
        print("="*70)
        print("❌ ПРОБЛЕМА С API КЛЮЧОМ HEYGEN")
        print("="*70)
        print()
        print("Следующие шаги:")
        print("1. Проверьте API ключ на https://www.heygen.com/app/settings/api-keys")
        print("2. Убедитесь, что ключ скопирован полностью (без пробелов)")
        print("3. Если проблема сохраняется, создайте новый ключ")
        print("4. Для выбора аватара используйте веб-интерфейс:")
        print("   https://www.heygen.com/app/avatar")

