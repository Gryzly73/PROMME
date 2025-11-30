"""
Тест валидности API ключа OpenAI

Этот скрипт проверяет, правильно ли настроен API ключ OpenAI и может ли он
использоваться для запросов к API.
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
env_path = Path(__file__).parent.parent.parent / "config" / ".env"
load_dotenv(env_path)

def analyze_api_key(api_key: str):
    """Анализирует API ключ и выводит информацию о нем"""
    print("="*70)
    print("АНАЛИЗ API КЛЮЧА OPENAI")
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
            print(f"   Начало: {api_key[:20]}...")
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
        print("   ⚠️  Получите реальный ключ на https://platform.openai.com/")
    
    print()
    print("="*70)
    print()

def test_api_key():
    """Тестирует API ключ OpenAI"""
    api_key = os.environ.get("OPENAI_API_KEY")
    
    if not api_key:
        print("❌ OPENAI_API_KEY не найден в переменных окружения")
        print("   Проверьте файл config/.env")
        return False
    
    # Анализируем ключ
    analyze_api_key(api_key)
    
    print("ТЕСТИРОВАНИЕ API КЛЮЧА OPENAI")
    print("="*70)
    print()
    
    # Тест 1: Простой запрос к API (список моделей)
    print("Тест 1: Получение списка моделей...")
    print(f"   Используемый ключ: {api_key[:20]}...{api_key[-5:] if len(api_key) > 25 else '***'}")
    print(f"   Endpoint: GET https://api.openai.com/v1/models")
    url = "https://api.openai.com/v1/models"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        
        print(f"📥 Получен ответ:")
        print(f"   Status Code: {response.status_code}")
        print(f"   Status: {response.reason}")
        print()
        
        if response.status_code == 200:
            try:
                data = response.json()
                models = data.get("data", [])
                
                print("="*70)
                print("✅ УСПЕХ! API КЛЮЧ РАБОТАЕТ!")
                print("="*70)
                print()
                print(f"📊 Получено моделей: {len(models)}")
                print()
                
                if models:
                    print("📋 Примеры доступных моделей:")
                    print("-"*70)
                    # Показываем разные типы моделей
                    model_types = {}
                    for model in models[:20]:  # Первые 20 для анализа
                        model_id = model.get("id", "N/A")
                        # Группируем по типам
                        if "gpt" in model_id.lower():
                            model_type = "GPT"
                        elif "dall-e" in model_id.lower() or "dall" in model_id.lower():
                            model_type = "DALL-E"
                        elif "whisper" in model_id.lower():
                            model_type = "Whisper"
                        elif "tts" in model_id.lower() or "audio" in model_id.lower():
                            model_type = "TTS/Audio"
                        elif "embedding" in model_id.lower():
                            model_type = "Embeddings"
                        else:
                            model_type = "Other"
                        
                        if model_type not in model_types:
                            model_types[model_type] = []
                        model_types[model_type].append(model_id)
                    
                    for model_type, model_list in model_types.items():
                        print(f"   {model_type}:")
                        for model_id in model_list[:3]:  # Показываем первые 3 каждого типа
                            print(f"      • {model_id}")
                        if len(model_list) > 3:
                            print(f"      ... и еще {len(model_list) - 3}")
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
            print("💡 Решение: Получите новый ключ на https://platform.openai.com/api-keys")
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
            print("   - Исчерпан лимит запросов")
            print()
            print("💡 Решения:")
            print("   1. Проверьте ключ на https://platform.openai.com/api-keys")
            print("   2. Убедитесь, что ключ активен и имеет нужные права")
            print("   3. Проверьте баланс аккаунта")
            print("   4. Проверьте, что ключ скопирован полностью (без пробелов)")
            return False
            
        elif response.status_code == 429:
            print("="*70)
            print("⚠️  ОШИБКА 429: Превышен лимит запросов")
            print("="*70)
            print("   Подождите несколько минут и попробуйте снова")
            print("   Или проверьте лимиты на https://platform.openai.com/usage")
            return False
            
        else:
            print("="*70)
            print(f"❌ ОШИБКА {response.status_code}: {response.reason}")
            print("="*70)
            try:
                error_data = response.json()
                if "error" in error_data:
                    error_msg = error_data["error"]
                    print(f"   Сообщение: {error_msg.get('message', 'N/A')}")
                    print(f"   Тип: {error_msg.get('type', 'N/A')}")
            except:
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

def test_simple_completion():
    """Тестирует простой запрос на завершение текста (более сложный endpoint)"""
    api_key = os.environ.get("OPENAI_API_KEY")
    
    if not api_key:
        return False
    
    print("\nТест 2: Простой запрос на завершение текста...")
    print(f"   Используемый ключ: {api_key[:20]}...{api_key[-5:] if len(api_key) > 25 else '***'}")
    print(f"   Endpoint: POST https://api.openai.com/v1/chat/completions")
    print()
    print("   ⚠️  Этот тест делает реальный запрос и может потратить кредиты")
    print("   Пропускаем для безопасности")
    print()
    print("   💡 Если нужно протестировать - раскомментируйте код в скрипте")
    
    # Закомментировано для безопасности (чтобы не тратить кредиты)
    """
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "gpt-3.5-turbo",
        "messages": [
            {"role": "user", "content": "Say 'test'"}
        ],
        "max_tokens": 5
    }
    
    try:
        response = requests.post(url, json=data, headers=headers, timeout=30)
        if response.status_code == 200:
            print("   ✅ УСПЕХ! Chat completion работает")
            return True
        else:
            print(f"   ⚠️  Status {response.status_code}")
            return False
    except Exception as e:
        print(f"   ⚠️  Ошибка: {e}")
        return False
    """
    
    return True

if __name__ == "__main__":
    print()
    success = test_api_key()
    
    if success:
        test_simple_completion()
        print()
        print("="*70)
        print("✅ API КЛЮЧ OPENAI РАБОТАЕТ КОРРЕКТНО!")
        print("="*70)
        print()
        print("💡 Следующие шаги:")
        print("   1. Ключ готов к использованию")
        print("   2. Проверьте баланс на https://platform.openai.com/usage")
        print("   3. Используйте ключ в вашем коде")
    else:
        print()
        print("="*70)
        print("❌ ПРОБЛЕМА С API КЛЮЧОМ OPENAI")
        print("="*70)
        print()
        print("Следующие шаги:")
        print("1. Проверьте API ключ на https://platform.openai.com/api-keys")
        print("2. Убедитесь, что ключ скопирован полностью (без пробелов)")
        print("3. Проверьте баланс аккаунта")
        print("4. Если проблема сохраняется, создайте новый ключ")
        print("5. Убедитесь, что аккаунт верифицирован")

