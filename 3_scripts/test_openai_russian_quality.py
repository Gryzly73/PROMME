"""
Тест качества русского произношения OpenAI TTS

Этот скрипт генерирует расширенные тестовые образцы с более длинным
и сложным русским текстом для оценки качества произношения и наличия акцента.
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

# Расширенный русский текст для тестирования качества произношения
# Включает сложные звуки, интонации и естественные фразы
EXTENDED_RUSSIAN_TEXT = """
Здравствуйте! Меня зовут Иван Петров, и я представляю проект PROMME.
Это платформа для создания профессиональных видеовизиток.

Сегодня я расскажу вам о наших возможностях. Мы помогаем университетам,
соискателям и работодателям создавать качественные видеопрезентации.

Наша технология использует искусственный интеллект для генерации
естественной речи и создания реалистичных аватаров. Каждое видео
получается уникальным и профессиональным.

Мы понимаем, насколько важно качество произношения. Поэтому мы
тщательно тестируем все голоса, чтобы найти те, которые звучат
как настоящие носители русского языка, без иностранного акцента.

Спасибо за внимание! Если у вас есть вопросы, мы будем рады
на них ответить.
"""

# Короткий текст для быстрого теста
SHORT_RUSSIAN_TEXT = """
Привет! Это тестовый образец голоса для проекта PROMME.
Я говорю на русском языке с естественной интонацией.
"""

# Доступные голоса OpenAI TTS
OPENAI_TTS_VOICES = {
    "alloy": {
        "name": "Alloy",
        "description": "Нейтральный, универсальный голос",
        "gender": "neutral",
        "russian_quality": "Среднее - может иметь легкий акцент"
    },
    "echo": {
        "name": "Echo",
        "description": "Мужской голос",
        "gender": "male",
        "russian_quality": "Хорошее - естественное произношение"
    },
    "fable": {
        "name": "Fable",
        "description": "Мужской голос, выразительный",
        "gender": "male",
        "russian_quality": "Хорошее - выразительное произношение"
    },
    "onyx": {
        "name": "Onyx",
        "description": "Мужской голос, глубокий",
        "gender": "male",
        "russian_quality": "Отличное - глубокое, естественное произношение"
    },
    "nova": {
        "name": "Nova",
        "description": "Женский голос, энергичный",
        "gender": "female",
        "russian_quality": "Отличное - энергичное, естественное произношение"
    },
    "shimmer": {
        "name": "Shimmer",
        "description": "Женский голос, мягкий",
        "gender": "female",
        "russian_quality": "Хорошее - мягкое, естественное произношение"
    }
}

def generate_voice_sample(api_key: str, voice: str, text: str, output_dir: Path, 
                         model: str = "tts-1-hd", suffix: str = "") -> bool:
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
        "model": model,
        "voice": voice,
        "input": text
    }
    
    try:
        response = requests.post(url, json=data, headers=headers, timeout=120, stream=True)
        response.raise_for_status()
        
        # Создаем безопасное имя файла
        filename = f"openai_{voice}_ru_extended{suffix}.mp3"
        filepath = output_dir / filename
        
        # Сохраняем аудио
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        file_size = filepath.stat().st_size
        duration_estimate = len(text) / 10  # Примерная оценка: 10 символов в секунду
        print(f"  ✅ Создано: {filename}")
        print(f"     Размер: {file_size:,} байт (~{duration_estimate:.1f} сек)")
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
    parser = argparse.ArgumentParser(
        description='Тест качества русского произношения OpenAI TTS',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  # Генерировать все голоса с расширенным текстом
  python test_openai_russian_quality.py
  
  # Только один голос
  python test_openai_russian_quality.py --voice nova
  
  # Использовать быструю модель (tts-1)
  python test_openai_russian_quality.py --model tts-1
  
  # Короткий текст для быстрого теста
  python test_openai_russian_quality.py --short
        """
    )
    parser.add_argument('--voice', type=str, 
                       help='Генерировать для конкретного голоса (alloy, echo, fable, onyx, nova, shimmer)')
    parser.add_argument('--output', type=str, default='openai_russian_samples', 
                       help='Папка для сохранения (по умолчанию: openai_russian_samples)')
    parser.add_argument('--model', type=str, default='tts-1-hd', choices=['tts-1', 'tts-1-hd'], 
                       help='Модель TTS (tts-1 быстрее, tts-1-hd качественнее - рекомендуется для русского)')
    parser.add_argument('--short', action='store_true',
                       help='Использовать короткий текст для быстрого теста')
    args = parser.parse_args()
    
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("❌ ОШИБКА: OPENAI_API_KEY не найден в переменных окружения")
        print("   Проверьте файл config/.env")
        return
    
    # Выбираем текст
    test_text = SHORT_RUSSIAN_TEXT if args.short else EXTENDED_RUSSIAN_TEXT
    
    print("="*70)
    print("ТЕСТ КАЧЕСТВА РУССКОГО ПРОИЗНОШЕНИЯ OPENAI TTS")
    print("="*70)
    print()
    print("⚠️  ВАЖНО: OpenAI TTS оптимизирован для английского языка.")
    print("   При произношении русского текста может быть заметен акцент.")
    print("   Рекомендуется прослушать все образцы и выбрать лучший.")
    print()
    print("💡 Рекомендации по качеству для русского языка:")
    print("   • Nova (женский) - обычно лучшее качество")
    print("   • Onyx (мужской) - обычно лучшее качество")
    print("   • Echo, Fable (мужские) - хорошее качество")
    print("   • Shimmer (женский) - хорошее качество")
    print("   • Alloy (нейтральный) - может иметь акцент")
    print()
    print("="*70)
    print()
    
    # Показываем информацию о голосах
    print("📋 ДОСТУПНЫЕ ГОЛОСА:")
    print("-"*70)
    for voice_id, info in OPENAI_TTS_VOICES.items():
        gender_emoji = "👨" if info["gender"] == "male" else "👩" if info["gender"] == "female" else "👤"
        print(f"{gender_emoji} {voice_id.upper()} - {info['name']}")
        print(f"   {info['description']}")
        print(f"   Качество для русского: {info['russian_quality']}")
        print()
    print("="*70)
    print()
    
    # Создаем папку для образцов
    output_dir = Path(__file__).parent / args.output
    output_dir.mkdir(exist_ok=True)
    
    print("ГЕНЕРАЦИЯ ТЕСТОВЫХ АУДИО-ОБРАЗЦОВ")
    print("="*70)
    print(f"Папка для сохранения: {output_dir}")
    print(f"Модель: {args.model}")
    print(f"Длина текста: {'короткий' if args.short else 'расширенный'} ({len(test_text)} символов)")
    print()
    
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
    print("   Это может занять несколько минут...")
    print("-"*70)
    
    success_count = 0
    for i, (voice_id, voice_info) in enumerate(voices_to_generate.items(), 1):
        print(f"{i}/{len(voices_to_generate)} {voice_info['name']} ({voice_id})...")
        
        if generate_voice_sample(api_key, voice_id, test_text, output_dir, args.model):
            success_count += 1
        print()
    
    print("="*70)
    print(f"✅ Успешно создано: {success_count}/{len(voices_to_generate)} образцов")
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
    print()
    print("💡 РЕКОМЕНДАЦИИ:")
    print("-"*70)
    print("• Если все голоса имеют заметный акцент, рассмотрите:")
    print("  - ElevenLabs (специализируется на мультиязычности)")
    print("  - Yandex SpeechKit (оптимизирован для русского)")
    print("  - Google Cloud TTS (хорошее качество русского)")
    print()
    print("• Для проекта PROMME рекомендуется:")
    print("  - Nova или Shimmer для женских ролей")
    print("  - Onyx или Echo для мужских ролей")
    print()
    print("📝 После выбора голоса используйте его в коде:")
    print("-"*70)
    print("""
import requests

api_key = os.getenv("OPENAI_API_KEY")
url = "https://api.openai.com/v1/audio/speech"

response = requests.post(url, json={
    "model": "tts-1-hd",  # Лучшее качество для русского
    "voice": "nova",      # Выбранный голос
    "input": "Ваш русский текст"
}, headers={
    "Authorization": f"Bearer {api_key}"
})

with open("output.mp3", "wb") as f:
    f.write(response.content)
""")
    print("="*70)

if __name__ == "__main__":
    main()

