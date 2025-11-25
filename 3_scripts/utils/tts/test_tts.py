"""
Тестирование TTS (Text-to-Speech) генерации

Поддерживает:
- ElevenLabs TTS
- OpenAI TTS (включая тест качества русского произношения)

Использование:
    python utils/tts/test_tts.py --service elevenlabs
    python utils/tts/test_tts.py --service openai
    python utils/tts/test_tts.py --service openai --quality  # тест качества русского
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


def test_elevenlabs_tts():
    """Тестирует генерацию TTS с известным Voice ID (без использования /v1/voices)"""
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    voice_id = os.environ.get("ELEVENLABS_VOICE_ID")
    
    if not api_key:
        print("❌ ELEVENLABS_API_KEY не найден")
        return False
    
    # Если Voice ID не установлен, используем тестовый
    if not voice_id:
        print("⚠️  ELEVENLABS_VOICE_ID не установлен")
        print("   Используем тестовый Voice ID для проверки...")
        voice_id = "EXAVITQu4vr4xnSDxMaL"  # Анна
        print(f"   Тестовый Voice ID: {voice_id}")
    else:
        print(f"✅ Используем Voice ID из .env: {voice_id}")
    
    print()
    print("="*70)
    print("ТЕСТ ГЕНЕРАЦИИ TTS ELEVENLABS")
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
            output_dir = Path(__file__).parent.parent.parent / "output"
            output_dir.mkdir(exist_ok=True)
            output_file = output_dir / "test_tts_elevenlabs.mp3"
            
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
            return True
            
        elif response.status_code == 401:
            print()
            print("="*70)
            print("❌ ОШИБКА 401: Неавторизован")
            print("="*70)
            print("   API ключ неверный или истек срок действия")
            return False
            
        elif response.status_code == 404:
            print()
            print("="*70)
            print("❌ ОШИБКА 404: Voice ID не найден")
            print("="*70)
            print(f"   Voice ID '{voice_id}' не существует или недоступен")
            return False
            
        else:
            print()
            print("="*70)
            print(f"❌ ОШИБКА {response.status_code}")
            print("="*70)
            print(f"   Ответ: {response.text[:200]}")
            return False
            
    except Exception as e:
        print()
        print(f"❌ НЕОЖИДАННАЯ ОШИБКА: {e}")
        return False


def test_openai_tts_quality():
    """Тестирует качество русского произношения OpenAI TTS"""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("❌ OPENAI_API_KEY не найден")
        return
    
    # Расширенный русский текст для тестирования
    test_text = """
    Здравствуйте! Меня зовут Иван Петров, и я представляю проект PROMME.
    Это платформа для создания профессиональных видеовизиток.
    
    Сегодня я расскажу вам о наших возможностях. Мы помогаем университетам,
    соискателям и работодателям создавать качественные видеопрезентации.
    
    Наша технология использует искусственный интеллект для генерации
    естественной речи и создания реалистичных аватаров. Каждое видео
    получается уникальным и профессиональным.
    """
    
    # Доступные голоса OpenAI TTS
    voices = ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]
    
    print("="*70)
    print("ТЕСТ КАЧЕСТВА РУССКОГО ПРОИЗНОШЕНИЯ OPENAI TTS")
    print("="*70)
    print()
    print("⚠️  ВАЖНО: OpenAI TTS оптимизирован для английского языка.")
    print("   При произношении русского текста может быть заметен акцент.")
    print()
    
    output_dir = Path(__file__).parent.parent.parent / "output" / "openai_russian_samples"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"🎵 Генерирую тестовые аудио для {len(voices)} голосов...")
    print(f"📁 Папка для сохранения: {output_dir}")
    print("-"*70)
    
    url = "https://api.openai.com/v1/audio/speech"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    success_count = 0
    for i, voice in enumerate(voices, 1):
        print(f"{i}/{len(voices)} {voice.upper()}...", end=" ")
        
        data = {
            "model": "tts-1-hd",
            "voice": voice,
            "input": test_text
        }
        
        try:
            response = requests.post(url, json=data, headers=headers, timeout=120, stream=True)
            response.raise_for_status()
            
            filename = f"openai_{voice}_ru_extended.mp3"
            filepath = output_dir / filename
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            file_size = filepath.stat().st_size
            print(f"✅ Создано ({file_size:,} байт)")
            success_count += 1
            
        except Exception as e:
            print(f"❌ Ошибка: {e}")
    
    print()
    print("="*70)
    print(f"✅ Успешно создано: {success_count}/{len(voices)} образцов")
    print(f"📁 Файлы сохранены в: {output_dir}")
    print()
    print("🎧 ИНСТРУКЦИЯ ПО ПРОСЛУШИВАНИЮ:")
    print("-"*70)
    print("1. Прослушайте ВСЕ созданные .mp3 файлы")
    print("2. Обратите внимание на:")
    print("   • Естественность произношения")
    print("   • Отсутствие английского акцента")
    print("   • Правильность ударений")
    print("   • Интонацию и ритм")
    print("3. Выберите голос с наилучшим качеством для русского")


def main():
    parser = argparse.ArgumentParser(
        description='Тестирование TTS генерации'
    )
    parser.add_argument(
        '--service',
        choices=['elevenlabs', 'openai'],
        required=True,
        help='Сервис для тестирования'
    )
    parser.add_argument(
        '--quality',
        action='store_true',
        help='Для OpenAI: тест качества русского произношения (генерирует образцы)'
    )
    
    args = parser.parse_args()
    
    if args.service == "elevenlabs":
        test_elevenlabs_tts()
    elif args.service == "openai":
        if args.quality:
            test_openai_tts_quality()
        else:
            print("Для OpenAI используйте --quality для теста качества русского произношения")
            print("Или используйте основной workflow для генерации аудио")


if __name__ == "__main__":
    main()

