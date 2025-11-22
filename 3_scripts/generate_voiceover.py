"""
Простой скрипт для озвучки текста через ElevenLabs

Использование:
    # Из файла
    python generate_voiceover.py text.txt
    
    # Прямо из командной строки
    python generate_voiceover.py --text "Ваш текст здесь"
    
    # С SSML тегами
    python generate_voiceover.py text_with_ssml.txt
"""
import os
import sys
import argparse
from pathlib import Path
from dotenv import load_dotenv
from core.generate_audio import generate_audio_with_elevenlabs

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Загружаем .env
env_path = Path(__file__).parent / "config" / ".env"
load_dotenv(env_path)

def main():
    parser = argparse.ArgumentParser(
        description='Генерация озвучки текста через ElevenLabs',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:

1. Из текстового файла:
   python generate_voiceover.py my_text.txt

2. Прямо из командной строки:
   python generate_voiceover.py --text "Привет! Это тестовый текст."

3. С указанием выходной папки:
   python generate_voiceover.py my_text.txt --output ./audio_output

4. С кастомным именем файла:
   python generate_voiceover.py my_text.txt --name "my_audio"

Формат текста:
- Простой текст (без тегов)
- С SSML тегами для пауз: <break time="0.5s"/>
- С SSML тегами для выразительности: <emphasis level="strong">важно</emphasis>

Пример текста с SSML:
Здравствуйте! <break time="0.5s"/>
Меня зовут Иван Петров. <break time="1s"/>
Я представляю проект <emphasis level="moderate">PROMME</emphasis>.
        """
    )
    
    parser.add_argument('input_file', nargs='?', type=str,
                       help='Путь к текстовому файлу с текстом для озвучки')
    parser.add_argument('--text', type=str,
                       help='Текст для озвучки (если не указан файл)')
    parser.add_argument('--output', type=str, default='./output',
                       help='Папка для сохранения аудио (по умолчанию: ./output)')
    parser.add_argument('--name', type=str,
                       help='Имя для аудио файла (по умолчанию: из имени входного файла)')
    
    args = parser.parse_args()
    
    # Проверяем наличие текста
    text = None
    
    if args.text:
        text = args.text
        audio_name = args.name or "voiceover"
    elif args.input_file:
        input_path = Path(args.input_file)
        if not input_path.exists():
            print(f"❌ Файл не найден: {args.input_file}")
            return
        
        with open(input_path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        audio_name = args.name or input_path.stem
    else:
        print("❌ ОШИБКА: Не указан текст для озвучки")
        print("   Используйте: python generate_voiceover.py <файл.txt>")
        print("   Или: python generate_voiceover.py --text 'Ваш текст'")
        parser.print_help()
        return
    
    if not text or not text.strip():
        print("❌ ОШИБКА: Текст пустой")
        return
    
    # Проверяем креды
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    voice_id = os.environ.get("ELEVENLABS_VOICE_ID")
    
    if not api_key:
        print("❌ ОШИБКА: ELEVENLABS_API_KEY не найден в config/.env")
        return
    
    if not voice_id:
        print("❌ ОШИБКА: ELEVENLABS_VOICE_ID не найден в config/.env")
        print("   Выберите голос из eleven_labs/voice_library.csv")
        return
    
    print("="*70)
    print("ГЕНЕРАЦИЯ ОЗВУЧКИ")
    print("="*70)
    print(f"Текст: {text[:100]}{'...' if len(text) > 100 else ''}")
    print(f"Длина текста: {len(text)} символов")
    print(f"Выходная папка: {args.output}")
    print(f"Имя файла: {audio_name}")
    print()
    
    # Генерируем аудио
    print("🎵 Генерирую аудио...")
    print(f"   Используемый Voice ID: {voice_id}")
    print()
    
    try:
        audio_path = generate_audio_with_elevenlabs(
            script_text=text,
            output_dir=args.output,
            audio_title=audio_name,
            enable_audio_cutting=False
        )
    except Exception as e:
        print(f"❌ Исключение при генерации: {e}")
        import traceback
        traceback.print_exc()
        audio_path = None
    
    if audio_path:
        print()
        print("="*70)
        print("✅ УСПЕХ! Аудио создано")
        print("="*70)
        print(f"📁 Файл: {audio_path}")
        
        # Показываем размер файла
        file_size = Path(audio_path).stat().st_size
        print(f"📊 Размер: {file_size:,} байт ({file_size / 1024:.1f} KB)")
        
        # Примерная длительность (примерно 10 символов в секунду для русского)
        estimated_duration = len(text) / 10
        print(f"⏱️  Примерная длительность: ~{estimated_duration:.1f} секунд")
        print()
        print("💡 Следующие шаги:")
        print("   1. Прослушайте созданное аудио")
        print("   2. Если нужно, добавьте SSML теги для пауз и интонации")
        print("   3. Используйте это аудио для создания видео в HeyGen")
        print("="*70)
    else:
        print()
        print("="*70)
        print("❌ ОШИБКА: Не удалось создать аудио")
        print("="*70)
        print("Проверьте:")
        print("  1. Правильность API ключа ElevenLabs")
        print("  2. Правильность Voice ID")
        print("  3. Интернет-соединение")
        print("  4. Баланс аккаунта ElevenLabs")

if __name__ == "__main__":
    main()

