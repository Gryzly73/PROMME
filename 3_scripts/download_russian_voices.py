"""
Скрипт для выгрузки русских голосов ElevenLabs

Генерирует 8-секундные образцы для русских голосов и создает таблицу
с информацией о голосах и файлах.
"""
import os
import sys
import requests
import json
import csv
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Загружаем .env
env_path = Path(__file__).parent / "config" / ".env"
load_dotenv(env_path)

# Текст для 8-секундного образца (~80-100 символов)
SAMPLE_TEXT = """
Здравствуйте! Меня зовут Иван Петров. Я представляю проект PROMME - 
платформу для создания профессиональных видеовизиток. Наша технология 
использует искусственный интеллект для генерации естественной речи.
"""

def get_elevenlabs_voices(api_key: str):
    """Получает список всех голосов из ElevenLabs API"""
    url = "https://api.elevenlabs.io/v1/voices"
    headers = {
        "Accept": "application/json",
        "xi-api-key": api_key,
        "User-Agent": "PROMME-Video-Generator/1.0"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data.get("voices", [])
    except Exception as e:
        print(f"❌ Ошибка при получении списка голосов: {e}")
        return []

def filter_russian_voices(voices, limit=30):
    """Фильтрует русские голоса"""
    russian_voices = []
    
    # Ключевые слова для определения русских голосов
    russian_keywords = [
        "russian", "ru", "русск", "russia", "россия", 
        "anna", "анна", "dmitri", "дмитрий", "maria", "мария",
        "ivan", "иван", "elena", "елена", "sergey", "сергей"
    ]
    
    for voice in voices:
        voice_name = voice.get("name", "").lower()
        voice_id = voice.get("voice_id", "")
        labels = voice.get("labels", {})
        
        # Проверяем labels (приоритет - более точная информация)
        is_russian = False
        if labels:
            language = labels.get("language", "").lower()
            accent = labels.get("accent", "").lower()
            if "russian" in language or "russian" in accent or "ru" in language:
                is_russian = True
        
        # Проверяем имя голоса (если labels не дали результата)
        if not is_russian:
            is_russian = any(keyword in voice_name for keyword in russian_keywords)
        
        if is_russian:
            russian_voices.append(voice)
            if len(russian_voices) >= limit:
                break
    
    # Если не нашли достаточно по ключевым словам, берем первые N голосов
    # (модель eleven_multilingual_v2 поддерживает русский для всех голосов)
    if len(russian_voices) < limit:
        if len(russian_voices) == 0:
            print(f"⚠️  Не найдено голосов с явной пометкой 'Russian'")
            print(f"   Используем все доступные голоса (модель multilingual поддерживает русский)")
        else:
            print(f"⚠️  Найдено только {len(russian_voices)} голосов с пометкой 'Russian'")
            print(f"   Добавляем остальные голоса (модель multilingual поддерживает русский)")
        
        # Добавляем остальные голоса до лимита
        for voice in voices:
            if voice not in russian_voices:
                russian_voices.append(voice)
                if len(russian_voices) >= limit:
                    break
    
    return russian_voices[:limit]

def generate_voice_sample(api_key: str, voice_id: str, voice_name: str, 
                        output_dir: Path, text: str = SAMPLE_TEXT) -> tuple:
    """
    Генерирует 8-секундный образец голоса
    
    Returns:
        (success: bool, filename: str, file_size: int)
    """
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": api_key,
        "User-Agent": "PROMME-Video-Generator/1.0"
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
        # Создаем безопасное имя файла
        safe_name = "".join(c if c.isalnum() or c in (' ', '_', '-') else '_' for c in voice_name)
        safe_name = safe_name.replace(' ', '_')[:50]
        filename = f"{safe_name}_{voice_id[:8]}.mp3"
        filepath = output_dir / filename
        
        response = requests.post(url, json=data, headers=headers, timeout=60, stream=True)
        response.raise_for_status()
        
        # Сохраняем аудио
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        file_size = filepath.stat().st_size
        return True, filename, file_size
        
    except Exception as e:
        print(f"  ❌ Ошибка: {e}")
        return False, None, 0

def create_voice_table(voices_data: list, output_dir: Path):
    """Создает таблицу с информацией о голосах"""
    
    # CSV таблица
    csv_path = output_dir / "voice_library.csv"
    with open(csv_path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow([
            "№", "Voice ID", "Имя голоса", "Файл", "Размер (байт)", 
            "Пол", "Описание", "Категория", "Возраст"
        ])
        
        for i, voice_info in enumerate(voices_data, 1):
            writer.writerow([
                i,
                voice_info.get("voice_id", ""),
                voice_info.get("name", ""),
                voice_info.get("filename", ""),
                voice_info.get("file_size", 0),
                voice_info.get("gender", "N/A"),
                voice_info.get("description", ""),
                voice_info.get("category", "N/A"),
                voice_info.get("age", "N/A")
            ])
    
    # JSON таблица (для удобства программной обработки)
    json_path = output_dir / "voice_library.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(voices_data, f, ensure_ascii=False, indent=2)
    
    # Текстовая таблица (для быстрого просмотра)
    txt_path = output_dir / "voice_library.txt"
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write("="*100 + "\n")
        f.write("БИБЛИОТЕКА РУССКИХ ГОЛОСОВ ELEVENLABS\n")
        f.write("="*100 + "\n")
        f.write(f"Дата создания: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Всего голосов: {len(voices_data)}\n")
        f.write("="*100 + "\n\n")
        
        for i, voice_info in enumerate(voices_data, 1):
            f.write(f"{i}. {voice_info.get('name', 'N/A')}\n")
            f.write(f"   Voice ID: {voice_info.get('voice_id', 'N/A')}\n")
            f.write(f"   Файл: {voice_info.get('filename', 'N/A')}\n")
            f.write(f"   Размер: {voice_info.get('file_size', 0):,} байт\n")
            f.write(f"   Пол: {voice_info.get('gender', 'N/A')}\n")
            if voice_info.get('description'):
                f.write(f"   Описание: {voice_info.get('description')}\n")
            f.write("\n")
    
    print(f"\n📊 Таблицы созданы:")
    print(f"   - {csv_path.name} (CSV)")
    print(f"   - {json_path.name} (JSON)")
    print(f"   - {txt_path.name} (TXT)")

def main():
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        print("❌ ОШИБКА: ELEVENLABS_API_KEY не найден в переменных окружения")
        print("   Проверьте файл config/.env")
        return
    
    # Создаем структуру папок
    base_dir = Path(__file__).parent / "eleven_labs"
    library_dir = base_dir / "voice_library"
    library_dir.mkdir(parents=True, exist_ok=True)
    
    print("="*70)
    print("ВЫГРУЗКА РУССКИХ ГОЛОСОВ ELEVENLABS")
    print("="*70)
    print(f"Папка для библиотеки: {library_dir}")
    print(f"Количество голосов: 30")
    print(f"Длина образца: ~8 секунд")
    print()
    
    # Получаем список голосов
    print("📥 Получаю список голосов из ElevenLabs API...")
    all_voices = get_elevenlabs_voices(api_key)
    
    if not all_voices:
        print("❌ Не удалось получить список голосов")
        return
    
    print(f"✅ Получено {len(all_voices)} голосов")
    
    # Фильтруем русские голоса
    print("\n🔍 Фильтрую русские голоса...")
    russian_voices = filter_russian_voices(all_voices, limit=30)
    print(f"✅ Найдено {len(russian_voices)} русских голосов")
    print()
    
    # Генерируем образцы
    print("="*70)
    print("ГЕНЕРАЦИЯ ОБРАЗЦОВ")
    print("="*70)
    print()
    
    voices_data = []
    success_count = 0
    
    for i, voice in enumerate(russian_voices, 1):
        voice_id = voice.get("voice_id", "")
        voice_name = voice.get("name", "Unknown")
        labels = voice.get("labels", {})
        
        print(f"[{i}/{len(russian_voices)}] {voice_name} ({voice_id[:8]}...)", end=" ", flush=True)
        
        success, filename, file_size = generate_voice_sample(
            api_key, voice_id, voice_name, library_dir, SAMPLE_TEXT
        )
        
        if success:
            print(f"✅ ({file_size:,} байт)")
            success_count += 1
            
            voice_info = {
                "voice_id": voice_id,
                "name": voice_name,
                "filename": filename,
                "file_size": file_size,
                "gender": labels.get("gender", "N/A"),
                "age": labels.get("age", "N/A"),
                "accent": labels.get("accent", "N/A"),
                "description": voice.get("description", ""),
                "category": voice.get("category", "N/A"),
                "preview_url": voice.get("preview_url", "")
            }
            voices_data.append(voice_info)
        else:
            print("❌")
    
    print()
    print("="*70)
    print(f"✅ Успешно создано: {success_count}/{len(russian_voices)} образцов")
    print("="*70)
    print()
    
    # Создаем таблицы
    if voices_data:
        print("📊 Создаю таблицы с информацией о голосах...")
        create_voice_table(voices_data, base_dir)
        print()
    
    print("="*70)
    print("✅ ГОТОВО!")
    print("="*70)
    print(f"📁 Файлы сохранены в: {library_dir}")
    print(f"📊 Таблицы сохранены в: {base_dir}")
    print()
    print("💡 Инструкция:")
    print("   1. Прослушайте все образцы в папке voice_library/")
    print("   2. Используйте таблицу voice_library.csv для выбора голоса")
    print("   3. Скопируйте Voice ID из таблицы и добавьте в config/.env:")
    print("      ELEVENLABS_VOICE_ID=<voice_id>")
    print("="*70)

if __name__ == "__main__":
    main()

