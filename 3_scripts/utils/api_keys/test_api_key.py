"""
Тест валидности API ключа ElevenLabs

Этот скрипт проверяет, правильно ли настроен API ключ и может ли он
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
    print("АНАЛИЗ API КЛЮЧА")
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
    placeholder_values = ['your_', 'your_api_key', 'example', 'test', 'placeholder', 'xxx', 'aaa']
    key_lower = api_key.lower()
    if any(placeholder in key_lower for placeholder in placeholder_values):
        print()
        print("   ⚠️  ВНИМАНИЕ: Ключ содержит placeholder значения!")
        print("   ⚠️  Это не настоящий API ключ, а пример из документации")
        print("   ⚠️  Получите реальный ключ на https://elevenlabs.io/")
    
    print()
    print("="*70)
    print()

def test_api_key():
    """Тестирует API ключ ElevenLabs"""
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    
    if not api_key:
        print("❌ ELEVENLABS_API_KEY не найден в переменных окружения")
        print("   Проверьте файл config/.env")
        return False
    
    # Анализируем ключ
    analyze_api_key(api_key)
    
    print("ТЕСТИРОВАНИЕ API КЛЮЧА ELEVENLABS")
    print("="*70)
    print()
    
    # Тест 1: Получение списка голосов
    print("Тест 1: Получение списка голосов...")
    print(f"   Используемый ключ: {api_key[:15]}...{api_key[-5:] if len(api_key) > 20 else '***'}")
    print(f"   Endpoint: GET https://api.elevenlabs.io/v1/voices")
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
            print()
            print(f"   Проверяемый ключ: {api_key[:20]}...{api_key[-5:] if len(api_key) > 25 else '***'}")
            print("   Получите новый ключ на https://elevenlabs.io/")
            return False
        elif response.status_code == 403:
            print("❌ ОШИБКА 403: Доступ запрещен")
            print(f"   Проверяемый ключ: {api_key[:20]}...{api_key[-5:] if len(api_key) > 25 else '***'}")
            print(f"   Длина ключа: {len(api_key)} символов")
            if "help.elevenlabs.io" in response.url:
                print("   Запрос заблокирован Cloudflare")
                print("   Возможные причины:")
                print("   - API ключ не имеет доступа к этому endpoint")
                print("   - IP адрес заблокирован")
                print("   - Нужна верификация аккаунта")
                print("   - Ключ неверного формата или поврежден")
            else:
                print("   API ключ не имеет прав для доступа к списку голосов")
            print()
            print("💡 РЕШЕНИЯ:")
            print("   1. Проверьте ключ на https://elevenlabs.io/app/settings/api-keys")
            print("   2. Убедитесь, что ключ активен и имеет нужные права")
            print("   3. Проверьте, что ключ скопирован полностью (без пробелов)")
            print("   4. Попробуйте создать новый API ключ")
            print("   5. Используйте веб-интерфейс для выбора голоса")
            return False
        elif response.status_code == 429:
            print("⚠️  ОШИБКА 429: Превышен лимит запросов")
            print("   Подождите несколько минут и попробуйте снова")
            return False
        else:
            print(f"❌ ОШИБКА {response.status_code}: {response.reason}")
            print(f"   Ответ: {response.text[:200]}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ ТАЙМАУТ: Запрос занял слишком много времени")
        print("   Проверьте интернет-соединение")
        return False
    except requests.exceptions.ConnectionError:
        print("❌ ОШИБКА ПОДКЛЮЧЕНИЯ: Не удалось подключиться к API")
        print("   Проверьте интернет-соединение")
        return False
    except Exception as e:
        print(f"❌ НЕОЖИДАННАЯ ОШИБКА: {e}")
        return False

def test_tts_generation():
    """Тестирует генерацию речи (более простой endpoint)"""
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    voice_id = os.environ.get("ELEVENLABS_VOICE_ID")
    
    # Если Voice ID не установлен или это placeholder, используем известный тестовый
    if not voice_id or voice_id in ["your_voice_id_here", "YOUR_VOICE_ID_HERE", ""]:
        print("\n⚠️  ELEVENLABS_VOICE_ID не установлен или это placeholder")
        print("   Используем известный тестовый Voice ID для проверки API...")
        # Используем известный русский голос "Анна" для теста
        voice_id = "EXAVITQu4vr4xnSDxMaL"  # Анна - русский женский голос
        print(f"   Тестовый Voice ID: {voice_id} (Анна - русский женский голос)")
    else:
        print(f"\n✅ Используем Voice ID из .env: {voice_id}")
    
    print("\nТест 2: Генерация тестового аудио...")
    print(f"   Используемый ключ: {api_key[:15]}...{api_key[-5:] if len(api_key) > 20 else '***'}")
    print(f"   Voice ID: {voice_id}")
    print(f"   Endpoint: POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}")
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": api_key,
        "User-Agent": "PROMME-Video-Generator/1.0"
    }
    
    data = {
        "text": "Тест",
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75
        }
    }
    
    try:
        response = requests.post(url, json=data, headers=headers, timeout=30)
        
        if response.status_code == 200:
            print("✅ УСПЕХ! TTS генерация работает")
            return True
        else:
            print(f"⚠️  TTS тест вернул код {response.status_code}")
            return False
    except Exception as e:
        print(f"⚠️  Ошибка при тесте TTS: {e}")
        return False

if __name__ == "__main__":
    print()
    success = test_api_key()
    
    if success:
        test_tts_generation()
        print()
        print("="*70)
        print("✅ API КЛЮЧ РАБОТАЕТ КОРРЕКТНО!")
        print("="*70)
    else:
        print()
        print("="*70)
        print("❌ ПРОБЛЕМА С API КЛЮЧОМ")
        print("="*70)
        print()
        print("Следующие шаги:")
        print("1. Проверьте API ключ на https://elevenlabs.io/app/settings/api-keys")
        print("2. Убедитесь, что ключ скопирован полностью (без пробелов)")
        print("3. Если проблема сохраняется, создайте новый ключ")
        print("4. Для выбора голоса используйте веб-интерфейс:")
        print("   https://elevenlabs.io/app/voice-library")

