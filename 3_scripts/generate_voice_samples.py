"""
Генерация тестовых аудио-образцов для всех голосов

Этот скрипт создает короткие тестовые аудио для каждого голоса,
чтобы вы могли прослушать их локально и выбрать подходящий.

Использование:
    python generate_voice_samples.py              # Все голоса
    python generate_voice_samples.py --russian    # Только русские
    python generate_voice_samples.py --voice-id <ID>  # Конкретный голос
"""
import os
import sys
import requests
from pathlib import Path
from dotenv import load_dotenv
from core.get_api_resources import (
    get_elevenlabs_voices,
    get_elevenlabs_russian_voices
)

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Загружаем .env
env_path = Path(__file__).parent / "config" / ".env"
load_dotenv(env_path)

# Тестовый текст для генерации образца
TEST_TEXT_RU = """
Привет! Это тестовый образец голоса для проекта PROMME.
Я могу говорить на русском языке с естественной интонацией.
"""

TEST_TEXT_EN = """
Hello! This is a voice sample for the PROMME project.
I can speak English with natural intonation.
"""

def generate_voice_sample(api_key: str, voice_id: str, voice_name: str, output_dir: Path, text: str = TEST_TEXT_RU) -> bool:
    """
    Генерирует тестовое аудио для голоса
    
    Returns:
        True если успешно, False если ошибка
    """
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": api_key
    }
    
    data = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75
        }
    }
    
    try:
        response = requests.post(url, json=data, headers=headers, stream=True, timeout=60)
        response.raise_for_status()
        
        # Создаем безопасное имя файла
        safe_name = "".join(c if c.isalnum() or c in (' ', '_', '-') else '_' for c in voice_name)
        safe_name = safe_name.replace(' ', '_')[:50]
        filename = f"{safe_name}_{voice_id[:8]}.mp3"
        filepath = output_dir / filename
        
        # Сохраняем аудио
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        print(f"  ✅ Создано: {filename}")
        return True
        
    except Exception as e:
        print(f"  ❌ Ошибка: {e}")
        return False

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Генерация тестовых аудио-образцов голосов')
    parser.add_argument('--russian', action='store_true', help='Только русские голоса')
    parser.add_argument('--voice-id', type=str, help='Генерировать для конкретного voice_id')
    parser.add_argument('--output', type=str, default='voice_samples', help='Папка для сохранения (по умолчанию: voice_samples)')
    args = parser.parse_args()
    
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        print("❌ ОШИБКА: ELEVENLABS_API_KEY не найден в переменных окружения")
        return
    
    # Создаем папку для образцов
    output_dir = Path(__file__).parent / args.output
    output_dir.mkdir(exist_ok=True)
    
    print("="*70)
    print("ГЕНЕРАЦИЯ ТЕСТОВЫХ АУДИО-ОБРАЗЦОВ")
    print("="*70)
    print(f"Папка для сохранения: {output_dir}")
    print()
    
    # Получаем список голосов
    if args.voice_id:
        all_voices = get_elevenlabs_voices(api_key)
        voices = [v for v in all_voices if v.get("voice_id") == args.voice_id]
        if not voices:
            print(f"❌ Голос с ID {args.voice_id} не найден")
            return
    elif args.russian:
        voices = get_elevenlabs_russian_voices(api_key)
        print(f"🇷🇺 Найдено {len(voices)} русских голосов")
    else:
        voices = get_elevenlabs_voices(api_key)
        print(f"🌍 Найдено {len(voices)} голосов")
    
    if not voices:
        print("❌ Не удалось получить список голосов")
        return
    
    print(f"\n🎵 Генерирую тестовые аудио для {len(voices)} голосов...")
    print("-"*70)
    
    success_count = 0
    for i, voice in enumerate(voices, 1):
        voice_id = voice.get("voice_id")
        voice_name = voice.get("name", "Unknown")
        
        # Определяем язык для тестового текста
        labels = voice.get("labels", {})
        language = labels.get("language", "").lower()
        text = TEST_TEXT_RU if "russian" in language or "ru" in language else TEST_TEXT_EN
        
        print(f"{i}/{len(voices)} {voice_name}...", end=" ")
        
        if generate_voice_sample(api_key, voice_id, voice_name, output_dir, text):
            success_count += 1
    
    print()
    print("="*70)
    print(f"✅ Успешно создано: {success_count}/{len(voices)} образцов")
    print(f"📁 Файлы сохранены в: {output_dir}")
    print()
    print("💡 Инструкция:")
    print("   1. Прослушайте все созданные .mp3 файлы")
    print("   2. Выберите понравившийся голос")
    print("   3. Найдите его voice_id в имени файла (последние 8 символов)")
    print("   4. Добавьте в config/.env: ELEVENLABS_VOICE_ID=<voice_id>")
    print("="*70)

if __name__ == "__main__":
    main()

