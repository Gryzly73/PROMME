"""
Тест и генерация образцов голосов OpenAI TTS

OpenAI TTS API предоставляет несколько голосов для синтеза речи.
Этот скрипт генерирует тестовые аудио для каждого голоса.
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

# Доступные голоса OpenAI TTS
OPENAI_TTS_VOICES = {
    "alloy": {
        "name": "Alloy",
        "description": "Нейтральный, универсальный голос",
        "gender": "neutral"
    },
    "echo": {
        "name": "Echo",
        "description": "Мужской голос",
        "gender": "male"
    },
    "fable": {
        "name": "Fable",
        "description": "Мужской голос, выразительный",
        "gender": "male"
    },
    "onyx": {
        "name": "Onyx",
        "description": "Мужской голос, глубокий",
        "gender": "male"
    },
    "nova": {
        "name": "Nova",
        "description": "Женский голос, энергичный",
        "gender": "female"
    },
    "shimmer": {
        "name": "Shimmer",
        "description": "Женский голос, мягкий",
        "gender": "female"
    }
}

# Тестовые тексты для разных языков
TEST_TEXT_RU = """
Привет! Это тестовый образец голоса OpenAI TTS для проекта PROMME.
Я могу говорить на русском языке с естественной интонацией.
"""

TEST_TEXT_EN = """
Hello! This is a test sample of OpenAI TTS voice for the PROMME project.
I can speak English with natural intonation and clarity.
"""

def list_available_voices():
    """Показывает список доступных голосов OpenAI TTS"""
    print("="*70)
    print("ДОСТУПНЫЕ ГОЛОСА OPENAI TTS")
    print("="*70)
    print()
    
    print("📋 OpenAI TTS предоставляет следующие голоса:")
    print("-"*70)
    
    for voice_id, info in OPENAI_TTS_VOICES.items():
        gender_emoji = "👨" if info["gender"] == "male" else "👩" if info["gender"] == "female" else "👤"
        print(f"{gender_emoji} {voice_id.upper()}")
        print(f"   Имя: {info['name']}")
        print(f"   Описание: {info['description']}")
        print(f"   Пол: {info['gender']}")
        print()
    
    print("="*70)
    print()

def generate_voice_sample(api_key: str, voice: str, text: str, output_dir: Path, language: str = "ru") -> bool:
    """
    Генерирует тестовое аудио для голоса OpenAI TTS
    
    Returns:
        True если успешно, False если ошибка
    """
    url = "https://api.openai.com/v1/audio/speech"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "tts-1",  # или "tts-1-hd" для более высокого качества
        "voice": voice,
        "input": text
    }
    
    try:
        response = requests.post(url, json=data, headers=headers, timeout=60, stream=True)
        response.raise_for_status()
        
        # Создаем безопасное имя файла
        filename = f"openai_tts_{voice}_{language}.mp3"
        filepath = output_dir / filename
        
        # Сохраняем аудио
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        file_size = filepath.stat().st_size
        print(f"  ✅ Создано: {filename} ({file_size} байт)")
        return True
        
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            print(f"  ❌ Ошибка 401: Неверный API ключ")
        elif e.response.status_code == 429:
            print(f"  ❌ Ошибка 429: Превышен лимит запросов")
        else:
            print(f"  ❌ Ошибка {e.response.status_code}: {e}")
        return False
    except Exception as e:
        print(f"  ❌ Ошибка: {e}")
        return False

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Генерация тестовых аудио-образцов голосов OpenAI TTS')
    parser.add_argument('--voice', type=str, help='Генерировать для конкретного голоса (alloy, echo, fable, onyx, nova, shimmer)')
    parser.add_argument('--output', type=str, default='openai_voice_samples', help='Папка для сохранения (по умолчанию: openai_voice_samples)')
    parser.add_argument('--language', type=str, default='ru', choices=['ru', 'en'], help='Язык тестового текста (ru или en)')
    parser.add_argument('--model', type=str, default='tts-1', choices=['tts-1', 'tts-1-hd'], help='Модель TTS (tts-1 быстрее, tts-1-hd качественнее)')
    args = parser.parse_args()
    
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("❌ ОШИБКА: OPENAI_API_KEY не найден в переменных окружения")
        print("   Проверьте файл config/.env")
        return
    
    # Показываем список голосов
    list_available_voices()
    
    # Создаем папку для образцов
    output_dir = Path(__file__).parent / args.output
    output_dir.mkdir(exist_ok=True)
    
    print("="*70)
    print("ГЕНЕРАЦИЯ ТЕСТОВЫХ АУДИО-ОБРАЗЦОВ")
    print("="*70)
    print(f"Папка для сохранения: {output_dir}")
    print(f"Язык: {args.language.upper()}")
    print(f"Модель: {args.model}")
    print()
    
    # Выбираем текст в зависимости от языка
    test_text = TEST_TEXT_RU if args.language == 'ru' else TEST_TEXT_EN
    
    # Определяем, какие голоса генерировать
    if args.voice:
        if args.voice.lower() in OPENAI_TTS_VOICES:
            voices_to_generate = {args.voice.lower(): OPENAI_TTS_VOICES[args.voice.lower()]}
        else:
            print(f"❌ Неизвестный голос: {args.voice}")
            print(f"   Доступные: {', '.join(OPENAI_TTS_VOICES.keys())}")
            return
    else:
        voices_to_generate = OPENAI_TTS_VOICES
    
    print(f"🎵 Генерирую тестовые аудио для {len(voices_to_generate)} голосов...")
    print("-"*70)
    
    success_count = 0
    for i, (voice_id, voice_info) in enumerate(voices_to_generate.items(), 1):
        print(f"{i}/{len(voices_to_generate)} {voice_info['name']} ({voice_id})...", end=" ")
        
        if generate_voice_sample(api_key, voice_id, test_text, output_dir, args.language):
            success_count += 1
    
    print()
    print("="*70)
    print(f"✅ Успешно создано: {success_count}/{len(voices_to_generate)} образцов")
    print(f"📁 Файлы сохранены в: {output_dir}")
    print()
    print("💡 Инструкция:")
    print("   1. Прослушайте все созданные .mp3 файлы")
    print("   2. Выберите понравившийся голос")
    print("   3. Используйте его voice_id в коде:")
    print("      voice='alloy'  # или echo, fable, onyx, nova, shimmer")
    print()
    print("📝 Пример использования в коде:")
    print("-"*70)
    print("""
import requests

api_key = "ваш_ключ"
url = "https://api.openai.com/v1/audio/speech"

response = requests.post(url, json={
    "model": "tts-1",
    "voice": "nova",  # Выбранный голос
    "input": "Ваш текст здесь"
}, headers={
    "Authorization": f"Bearer {api_key}"
})

# Сохранить аудио
with open("output.mp3", "wb") as f:
    f.write(response.content)
""")
    print("="*70)

if __name__ == "__main__":
    main()

