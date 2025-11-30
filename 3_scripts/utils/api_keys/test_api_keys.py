"""
Универсальный тест валидности API ключей

Поддерживает:
- ElevenLabs API
- OpenAI API
- HeyGen API

Использование:
    python utils/api_keys/test_api_keys.py --service elevenlabs
    python utils/api_keys/test_api_keys.py --service openai
    python utils/api_keys/test_api_keys.py --service heygen
    python utils/api_keys/test_api_keys.py --all  # тест всех ключей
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


def analyze_api_key(api_key: str, service: str):
    """Анализирует API ключ и выводит информацию о нем"""
    print("="*70)
    print(f"АНАЛИЗ API КЛЮЧА {service.upper()}")
    print("="*70)
    
    # Полное значение ключа (для отладки)
    print(f"📋 Полное значение ключа:")
    print(f"   {api_key}")
    print()
    
    # Длина ключа
    key_length = len(api_key)
    print(f"📏 Длина ключа: {key_length} символов")
    
    # Проверка формата в зависимости от сервиса
    print(f"🔍 Формат ключа:")
    
    if service == "elevenlabs":
        if api_key.startswith('sk_'):
            print("   ✅ Начинается с 'sk_' (новый формат ElevenLabs)")
            prefix = "sk_"
        elif api_key.startswith('xi_'):
            print("   ✅ Начинается с 'xi_' (старый формат ElevenLabs)")
            prefix = "xi_"
        else:
            print(f"   ⚠️  Начинается с '{api_key[:5]}...' (нестандартный формат)")
            print("   ⚠️  Ожидается формат 'sk_...' или 'xi_...'")
            prefix = None
    elif service == "openai":
        if api_key.startswith('sk-'):
            print("   ✅ Начинается с 'sk-' (стандартный формат OpenAI)")
            prefix = "sk-"
        elif api_key.startswith('sk_proj-'):
            print("   ✅ Начинается с 'sk_proj-' (проектный ключ OpenAI)")
            prefix = "sk_proj-"
        elif api_key.startswith('org-'):
            print("   ✅ Начинается с 'org-' (организационный ключ)")
            prefix = "org-"
        else:
            print(f"   ⚠️  Начинается с '{api_key[:10]}...' (нестандартный формат)")
            print("   ⚠️  Ожидается формат 'sk-...' или 'sk_proj-...'")
            prefix = None
    elif service == "heygen":
        if len(api_key) > 20:
            print("   ✅ Длина ключа выглядит корректной")
        else:
            print("   ⚠️  Ключ слишком короткий (возможно, скопирован не полностью)")
        prefix = None
    else:
        prefix = None
    
    # Структура ключа
    if prefix:
        body_length = key_length - len(prefix)
        print(f"   Префикс: {prefix} ({len(prefix)} символов)")
        print(f"   Тело ключа: {body_length} символов")
    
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
        print(f"   Начало: {api_key[:15]}...")
        print(f"   Конец: ...{api_key[-10:]}")
    else:
        print(f"   ⚠️  Ключ слишком короткий (возможно, скопирован не полностью)")
    
    # Проверка на placeholder значения
    placeholder_values = ['your_', 'your_api_key', 'example', 'test', 'placeholder', 'xxx', 'aaa', 'sk-xxx']
    key_lower = api_key.lower()
    if any(placeholder in key_lower for placeholder in placeholder_values):
        print()
        print("   ⚠️  ВНИМАНИЕ: Ключ содержит placeholder значения!")
        print("   ⚠️  Это не настоящий API ключ, а пример из документации")
        if service == "elevenlabs":
            print("   ⚠️  Получите реальный ключ на https://elevenlabs.io/")
        elif service == "openai":
            print("   ⚠️  Получите реальный ключ на https://platform.openai.com/")
        elif service == "heygen":
            print("   ⚠️  Получите реальный ключ на https://www.heygen.com/")
    
    print()
    print("="*70)
    print()


def test_elevenlabs_key(api_key: str) -> bool:
    """Тестирует API ключ ElevenLabs"""
    analyze_api_key(api_key, "elevenlabs")
    
    print("ТЕСТИРОВАНИЕ API КЛЮЧА ELEVENLABS")
    print("="*70)
    print()
    
    # Тест 1: Получение списка голосов
    print("Тест 1: Получение списка голосов...")
    url = "https://api.elevenlabs.io/v1/voices"
    headers = {
        "Accept": "application/json",
        "xi-api-key": api_key,
        "User-Agent": "PROMME-Video-Generator/1.0"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            voices = data.get("voices", [])
            print(f"✅ УСПЕХ! Получено {len(voices)} голосов")
            return True
        elif response.status_code == 401:
            print("❌ ОШИБКА 401: Неавторизован")
            print("   API ключ неверный или истек срок действия")
            return False
        elif response.status_code == 403:
            print("❌ ОШИБКА 403: Доступ запрещен")
            print("   Возможные причины:")
            print("   - IP адрес заблокирован")
            print("   - Нужна верификация аккаунта")
            print("   - Ключ неверного формата")
            return False
        else:
            print(f"❌ ОШИБКА {response.status_code}: {response.reason}")
            return False
            
    except Exception as e:
        print(f"❌ НЕОЖИДАННАЯ ОШИБКА: {e}")
        return False


def test_openai_key(api_key: str) -> bool:
    """Тестирует API ключ OpenAI"""
    analyze_api_key(api_key, "openai")
    
    print("ТЕСТИРОВАНИЕ API КЛЮЧА OPENAI")
    print("="*70)
    print()
    
    # Тест 1: Получение списка моделей
    print("Тест 1: Получение списка моделей...")
    url = "https://api.openai.com/v1/models"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            models = data.get("data", [])
            print(f"✅ УСПЕХ! Получено {len(models)} моделей")
            return True
        elif response.status_code == 401:
            print("❌ ОШИБКА 401: Неавторизован")
            print("   API ключ неверный или истек срок действия")
            return False
        elif response.status_code == 403:
            print("❌ ОШИБКА 403: Доступ запрещен")
            return False
        else:
            print(f"❌ ОШИБКА {response.status_code}: {response.reason}")
            return False
            
    except Exception as e:
        print(f"❌ НЕОЖИДАННАЯ ОШИБКА: {e}")
        return False


def test_heygen_key(api_key: str) -> bool:
    """Тестирует API ключ HeyGen"""
    analyze_api_key(api_key, "heygen")
    
    print("ТЕСТИРОВАНИЕ API КЛЮЧА HEYGEN")
    print("="*70)
    print()
    
    # Пробуем разные endpoints
    endpoints = [
        "https://api.heygen.com/v1/avatar.list",
        "https://api.heygen.com/v2/avatars",
        "https://api.heygen.com/v1/avatars",
    ]
    
    headers = {
        "X-Api-Key": api_key,
        "Accept": "application/json",
        "User-Agent": "PROMME-Video-Generator/1.0"
    }
    
    for url in endpoints:
        print(f"Пробую: {url}...", end=" ")
        try:
            response = requests.get(url, headers=headers, timeout=30)
            if response.status_code == 200:
                print("✅ УСПЕХ!")
                data = response.json()
                avatars = data.get("data", {}).get("avatars", []) or data.get("avatars", [])
                print(f"   Получено аватаров: {len(avatars)}")
                return True
            elif response.status_code == 401:
                print("❌ 401 (неверный ключ)")
            elif response.status_code == 403:
                print("❌ 403 (доступ запрещен)")
            else:
                print(f"❌ {response.status_code}")
        except Exception as e:
            print(f"❌ Ошибка: {str(e)[:30]}")
    
    return False


def main():
    parser = argparse.ArgumentParser(
        description='Тест валидности API ключей',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--service',
        choices=['elevenlabs', 'openai', 'heygen'],
        help='Сервис для тестирования'
    )
    parser.add_argument(
        '--all',
        action='store_true',
        help='Тестировать все доступные ключи'
    )
    
    args = parser.parse_args()
    
    if args.all:
        # Тестируем все доступные ключи
        results = {}
        
        # ElevenLabs
        api_key = os.environ.get("ELEVENLABS_API_KEY")
        if api_key:
            print("\n" + "="*70)
            print("ТЕСТИРОВАНИЕ ELEVENLABS")
            print("="*70 + "\n")
            results['elevenlabs'] = test_elevenlabs_key(api_key)
        else:
            print("\n⚠️  ELEVENLABS_API_KEY не найден, пропускаем")
        
        # OpenAI
        api_key = os.environ.get("OPENAI_API_KEY")
        if api_key:
            print("\n" + "="*70)
            print("ТЕСТИРОВАНИЕ OPENAI")
            print("="*70 + "\n")
            results['openai'] = test_openai_key(api_key)
        else:
            print("\n⚠️  OPENAI_API_KEY не найден, пропускаем")
        
        # HeyGen
        api_key = os.environ.get("HEYGEN_API_KEY")
        if api_key:
            print("\n" + "="*70)
            print("ТЕСТИРОВАНИЕ HEYGEN")
            print("="*70 + "\n")
            results['heygen'] = test_heygen_key(api_key)
        else:
            print("\n⚠️  HEYGEN_API_KEY не найден, пропускаем")
        
        # Итоги
        print("\n" + "="*70)
        print("ИТОГИ ТЕСТИРОВАНИЯ")
        print("="*70)
        for service, success in results.items():
            status = "✅ РАБОТАЕТ" if success else "❌ НЕ РАБОТАЕТ"
            print(f"{service.upper():15} {status}")
        
    elif args.service == "elevenlabs":
        api_key = os.environ.get("ELEVENLABS_API_KEY")
        if not api_key:
            print("❌ ELEVENLABS_API_KEY не найден в переменных окружения")
            print("   Проверьте файл config/.env")
            return
        test_elevenlabs_key(api_key)
        
    elif args.service == "openai":
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            print("❌ OPENAI_API_KEY не найден в переменных окружения")
            print("   Проверьте файл config/.env")
            return
        test_openai_key(api_key)
        
    elif args.service == "heygen":
        api_key = os.environ.get("HEYGEN_API_KEY")
        if not api_key:
            print("❌ HEYGEN_API_KEY не найден в переменных окружения")
            print("   Проверьте файл config/.env")
            return
        test_heygen_key(api_key)
        
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

