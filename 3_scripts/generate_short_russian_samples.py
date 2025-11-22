"""
Генерация коротких 10-секундных образцов русских голосов

Создает множество коротких образцов для всех доступных голосов OpenAI TTS
с разными текстами для лучшей оценки качества произношения.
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

# Короткие русские тексты (~10 секунд каждый)
# Примерно 80-100 символов для 10 секунд речи
RUSSIAN_TEXTS = [
    "Здравствуйте! Меня зовут Иван Петров. Я представляю проект PROMME - платформу для создания профессиональных видеовизиток.",
    
    "Сегодня я расскажу вам о наших возможностях. Мы помогаем университетам, соискателям и работодателям создавать качественные презентации.",
    
    "Наша технология использует искусственный интеллект для генерации естественной речи и создания реалистичных аватаров. Каждое видео получается уникальным.",
    
    "Мы понимаем, насколько важно качество произношения. Поэтому мы тщательно тестируем все голоса, чтобы найти лучшие варианты для русского языка.",
    
    "Привет! Это тестовый образец голоса для проекта PROMME. Я говорю на русском языке с естественной интонацией и правильными ударениями.",
    
    "Добро пожаловать в PROMME! Наша платформа позволяет создавать профессиональные видеовизитки с использованием передовых технологий искусственного интеллекта.",
    
    "Качество речи имеет огромное значение. Мы стремимся к тому, чтобы каждый голос звучал естественно, как у настоящего носителя русского языка.",
    
    "Спасибо за внимание! Если у вас есть вопросы о наших возможностях, мы будем рады на них ответить. До свидания!",
    
    "Русский язык богат и выразителен. Правильное произношение, интонация и ударения делают речь понятной и приятной для слушателя.",
    
    "Технологии синтеза речи постоянно совершенствуются. Мы выбираем только лучшие решения для создания качественного контента на русском языке."
]

# Доступные голоса OpenAI TTS
OPENAI_TTS_VOICES = {
    "alloy": {"name": "Alloy", "gender": "neutral"},
    "echo": {"name": "Echo", "gender": "male"},
    "fable": {"name": "Fable", "gender": "male"},
    "onyx": {"name": "Onyx", "gender": "male"},
    "nova": {"name": "Nova", "gender": "female"},
    "shimmer": {"name": "Shimmer", "gender": "female"}
}

def generate_sample(api_key: str, voice: str, text: str, output_dir: Path, 
                   text_index: int, model: str = "tts-1-hd") -> bool:
    """Генерирует один образец"""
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
        response = requests.post(url, json=data, headers=headers, timeout=60, stream=True)
        response.raise_for_status()
        
        filename = f"ru_{voice}_{text_index:02d}.mp3"
        filepath = output_dir / filename
        
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        file_size = filepath.stat().st_size
        print(f"  ✅ {filename} ({file_size:,} байт)")
        return True
        
    except Exception as e:
        print(f"  ❌ Ошибка: {e}")
        return False

def main():
    import argparse
    parser = argparse.ArgumentParser(
        description='Генерация коротких 10-секундных образцов русских голосов',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('--voice', type=str, 
                       help='Генерировать для конкретного голоса (alloy, echo, fable, onyx, nova, shimmer)')
    parser.add_argument('--output', type=str, default='russian_voice_samples', 
                       help='Папка для сохранения')
    parser.add_argument('--model', type=str, default='tts-1-hd', choices=['tts-1', 'tts-1-hd'],
                       help='Модель TTS')
    parser.add_argument('--count', type=int, default=10,
                       help='Количество образцов для каждого голоса (по умолчанию: 10)')
    args = parser.parse_args()
    
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("❌ ОШИБКА: OPENAI_API_KEY не найден")
        return
    
    # Ограничиваем количество текстов
    texts_to_use = RUSSIAN_TEXTS[:args.count]
    
    # Создаем папку
    output_dir = Path(__file__).parent / args.output
    output_dir.mkdir(exist_ok=True)
    
    print("="*70)
    print("ГЕНЕРАЦИЯ КОРОТКИХ РУССКИХ ОБРАЗЦОВ (~10 секунд)")
    print("="*70)
    print(f"Папка: {output_dir}")
    print(f"Модель: {args.model}")
    print(f"Образцов на голос: {len(texts_to_use)}")
    print()
    
    # Определяем голоса
    if args.voice:
        if args.voice.lower() in OPENAI_TTS_VOICES:
            voices = {args.voice.lower(): OPENAI_TTS_VOICES[args.voice.lower()]}
        else:
            print(f"❌ Неизвестный голос: {args.voice}")
            return
    else:
        voices = OPENAI_TTS_VOICES
    
    total_samples = len(voices) * len(texts_to_use)
    print(f"🎵 Всего будет создано: {total_samples} образцов")
    print("   Это займет несколько минут...")
    print()
    print("-"*70)
    
    success_count = 0
    for voice_id, voice_info in voices.items():
        print(f"\n{voice_info['name']} ({voice_id}):")
        print("-"*70)
        
        for i, text in enumerate(texts_to_use, 1):
            print(f"  [{i}/{len(texts_to_use)}] ", end="", flush=True)
            if generate_sample(api_key, voice_id, text, output_dir, i, args.model):
                success_count += 1
    
    print()
    print("="*70)
    print(f"✅ Успешно создано: {success_count}/{total_samples} образцов")
    print(f"📁 Файлы сохранены в: {output_dir}")
    print()
    print("💡 Инструкция:")
    print("   1. Прослушайте все образцы для каждого голоса")
    print("   2. Обратите внимание на качество произношения")
    print("   3. Выберите голос с наилучшим качеством")
    print()
    print("⚠️  ВАЖНО: OpenAI TTS может иметь английский акцент.")
    print("   Если качество не устраивает, рассмотрите альтернативы:")
    print("   - ElevenLabs (много русских голосов)")
    print("   - Yandex SpeechKit (оптимизирован для русского)")
    print("   - Google Cloud TTS (хорошее качество)")
    print("="*70)

if __name__ == "__main__":
    main()

