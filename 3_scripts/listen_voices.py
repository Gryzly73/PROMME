"""
Скрипт для прослушивания образцов голосов ElevenLabs

Использование:
    python listen_voices.py              # Показать все голоса с preview URL
    python listen_voices.py --russian    # Только русские голоса
    python listen_voices.py --open       # Открыть preview URL в браузере
"""
import os
import sys
import webbrowser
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

def print_voice_info(voice, index=None):
    """Выводит информацию о голосе с preview URL"""
    voice_id = voice.get("voice_id", "N/A")
    name = voice.get("name", "Unknown")
    description = voice.get("description", "")
    category = voice.get("category", "")
    preview_url = voice.get("preview_url", "")
    
    labels = voice.get("labels", {})
    language = labels.get("language", "")
    accent = labels.get("accent", "")
    age = labels.get("age", "")
    gender = labels.get("gender", "")
    
    prefix = f"{index}. " if index is not None else ""
    print(f"\n{prefix}{'='*70}")
    print(f"Имя: {name}")
    print(f"ID: {voice_id}")
    if description:
        print(f"Описание: {description}")
    if category:
        print(f"Категория: {category}")
    
    if labels:
        label_parts = []
        if language:
            label_parts.append(f"Язык: {language}")
        if accent:
            label_parts.append(f"Акцент: {accent}")
        if age:
            label_parts.append(f"Возраст: {age}")
        if gender:
            label_parts.append(f"Пол: {gender}")
        if label_parts:
            print(f"Характеристики: {', '.join(label_parts)}")
    
    if preview_url:
        print(f"🎵 Preview URL: {preview_url}")
        print(f"   (Скопируйте ссылку в браузер для прослушивания)")
    else:
        print("⚠️  Preview URL не доступен")
    
    print("="*70)

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Прослушивание образцов голосов ElevenLabs')
    parser.add_argument('--russian', action='store_true', help='Показать только русские голоса')
    parser.add_argument('--open', action='store_true', help='Открыть preview URL в браузере')
    parser.add_argument('--voice-id', type=str, help='Открыть preview для конкретного voice_id')
    args = parser.parse_args()
    
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        print("❌ ОШИБКА: ELEVENLABS_API_KEY не найден в переменных окружения")
        print("   Убедитесь, что файл config/.env существует и содержит API ключ")
        return
    
    print("="*70)
    print("ПОЛУЧЕНИЕ СПИСКА ГОЛОСОВ ИЗ ELEVENLABS...")
    print("="*70)
    
    if args.russian:
        voices = get_elevenlabs_russian_voices(api_key)
        print(f"\n✅ Найдено {len(voices)} русских голосов:")
    else:
        voices = get_elevenlabs_voices(api_key)
        print(f"\n✅ Найдено {len(voices)} голосов:")
    
    if not voices:
        print("❌ Не удалось получить список голосов.")
        print()
        print("💡 АЛЬТЕРНАТИВНЫЕ СПОСОБЫ:")
        print("   1. Используйте веб-интерфейс: https://elevenlabs.io/app/voice-library")
        print("   2. Запустите: python select_voice_manual.py")
        print("   3. Проверьте API ключ: python test_api_key.py")
        return
    
    # Если указан конкретный voice_id, открываем только его
    if args.voice_id:
        voice = next((v for v in voices if v.get("voice_id") == args.voice_id), None)
        if voice:
            preview_url = voice.get("preview_url")
            if preview_url:
                print(f"\n🎵 Открываю preview для голоса: {voice.get('name')}")
                webbrowser.open(preview_url)
            else:
                print(f"❌ Preview URL не доступен для голоса {args.voice_id}")
        else:
            print(f"❌ Голос с ID {args.voice_id} не найден")
        return
    
    # Выводим информацию о всех голосах
    for i, voice in enumerate(voices, 1):
        print_voice_info(voice, index=i)
    
    # Если нужно открыть все preview URL
    if args.open:
        print("\n🌐 Открываю все preview URL в браузере...")
        for voice in voices:
            preview_url = voice.get("preview_url")
            if preview_url:
                print(f"   Открываю: {voice.get('name')}")
                webbrowser.open(preview_url)
    
    # Показываем инструкцию
    print("\n" + "="*70)
    print("ИНСТРУКЦИЯ:")
    print("="*70)
    print("1. Скопируйте preview_url из списка выше")
    print("2. Вставьте в браузер для прослушивания")
    print("3. Или используйте: python listen_voices.py --open")
    print("4. Для конкретного голоса: python listen_voices.py --voice-id <ID>")
    print("5. После выбора голоса добавьте его ID в config/.env:")
    print("   ELEVENLABS_VOICE_ID=<скопированный_voice_id>")
    print("="*70)
    
    # Показываем русские голоса отдельно, если не использован флаг --russian
    if not args.russian:
        russian_voices = get_elevenlabs_russian_voices(api_key)
        if russian_voices:
            print(f"\n🇷🇺 РУССКИЕ ГОЛОСА ({len(russian_voices)}):")
            print("-"*70)
            for voice in russian_voices:
                print(f"  • {voice.get('name')} (ID: {voice.get('voice_id')})")
            print("\n💡 Для просмотра только русских голосов: python listen_voices.py --russian")

if __name__ == "__main__":
    main()

