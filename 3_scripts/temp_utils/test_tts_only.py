"""
Тест генерации TTS без использования endpoint /v1/voices

Этот скрипт проверяет, может ли API ключ генерировать аудио,
даже если список голосов недоступен (403 ошибка).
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
env_path = Path(__file__).parent / "config" / ".env"
load_dotenv(env_path)

def test_tts_generation():
    """Тестирует генерацию TTS с известным Voice ID"""
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    voice_id = os.environ.get("ELEVENLABS_VOICE_ID")
    
    if not api_key:
        print("❌ ELEVENLABS_API_KEY не найден")
        return False
    
    # Если Voice ID не установлен, используем тестовый
    if not voice_id:
        print("⚠️  ELEVENLABS_VOICE_ID не установлен")
        print("   Используем тестовый Voice ID для проверки...")
        # Попробуем известный русский голос
        voice_id = "EXAVITQu4vr4xnSDxMaL"  # Анна
        print(f"   Тестовый Voice ID: {voice_id}")
    else:
        print(f"✅ Используем Voice ID из .env: {voice_id}")
    
    print()
    print("="*70)
    print("ТЕСТ ГЕНЕРАЦИИ TTS (без использования /v1/voices)")
    print("="*70)
    print()
    
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": api_key,
        "User-Agent": "PROMME-Video-Generator/1.0"
    }
    
    data = {
        "text": "Привет! Это тестовое аудио для проверки API ключа.",
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75
        }
    }
    
    try:
        print("Отправляю запрос на генерацию аудио...")
        response = requests.post(url, json=data, headers=headers, timeout=30, stream=True)
        
        if response.status_code == 200:
            # Сохраняем тестовое аудио
            output_dir = Path(__file__).parent / "test_output"
            output_dir.mkdir(exist_ok=True)
            output_file = output_dir / "test_tts.mp3"
            
            with open(output_file, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            file_size = output_file.stat().st_size
            print()
            print("="*70)
            print("✅ УСПЕХ! TTS ГЕНЕРАЦИЯ РАБОТАЕТ!")
            print("="*70)
            print(f"📁 Файл сохранен: {output_file}")
            print(f"📊 Размер файла: {file_size} байт")
            print()
            print("💡 ВЫВОД:")
            print("   API ключ работает корректно!")
            print("   Проблема только с endpoint /v1/voices (список голосов)")
            print("   Вы можете использовать любой Voice ID для генерации")
            print()
            print("📝 РЕКОМЕНДАЦИИ:")
            print("   1. Используйте веб-интерфейс для выбора голоса:")
            print("      https://elevenlabs.io/app/voice-library")
            print("   2. Скопируйте Voice ID и добавьте в config/.env")
            print("   3. Генерация аудио будет работать нормально")
            return True
            
        elif response.status_code == 401:
            print()
            print("="*70)
            print("❌ ОШИБКА 401: Неавторизован")
            print("="*70)
            print("   API ключ неверный или истек срок действия")
            print("   Получите новый ключ на https://elevenlabs.io/")
            return False
            
        elif response.status_code == 404:
            print()
            print("="*70)
            print("❌ ОШИБКА 404: Voice ID не найден")
            print("="*70)
            print(f"   Voice ID '{voice_id}' не существует или недоступен")
            print("   Попробуйте другой Voice ID")
            print()
            print("💡 Как получить правильный Voice ID:")
            print("   1. Откройте https://elevenlabs.io/app/voice-library")
            print("   2. Выберите голос")
            print("   3. Скопируйте Voice ID из URL или настроек")
            return False
            
        elif response.status_code == 403:
            print()
            print("="*70)
            print("❌ ОШИБКА 403: Доступ запрещен")
            print("="*70)
            print("   API ключ не имеет прав для генерации TTS")
            print("   Или запрос заблокирован Cloudflare")
            return False
            
        else:
            print()
            print("="*70)
            print(f"❌ ОШИБКА {response.status_code}")
            print("="*70)
            print(f"   Ответ: {response.text[:200]}")
            return False
            
    except requests.exceptions.Timeout:
        print()
        print("❌ ТАЙМАУТ: Запрос занял слишком много времени")
        return False
    except requests.exceptions.ConnectionError:
        print()
        print("❌ ОШИБКА ПОДКЛЮЧЕНИЯ: Не удалось подключиться к API")
        return False
    except Exception as e:
        print()
        print(f"❌ НЕОЖИДАННАЯ ОШИБКА: {e}")
        return False

if __name__ == "__main__":
    success = test_tts_generation()
    
    if not success:
        print()
        print("="*70)
        print("СЛЕДУЮЩИЕ ШАГИ:")
        print("="*70)
        print("1. Проверьте API ключ на https://elevenlabs.io/app/settings/api-keys")
        print("2. Убедитесь, что ключ активен и имеет права на TTS")
        print("3. Попробуйте создать новый API ключ")
        print("4. Проверьте интернет-соединение")

