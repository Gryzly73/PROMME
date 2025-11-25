"""
Утилиты для работы с голосами ElevenLabs.
"""

import csv
import json
from pathlib import Path


def load_voice_library():
    """Загружает библиотеку голосов из CSV файла."""
    script_dir = Path(__file__).resolve().parent.parent
    csv_path = script_dir / "eleven_labs" / "voice_library.csv"
    json_path = script_dir / "eleven_labs" / "voice_library.json"
    
    voices = []
    
    # Пробуем загрузить из JSON (более полная информация)
    if json_path.exists():
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                voices = json.load(f)
            return voices
        except:
            pass
    
    # Если JSON не доступен, загружаем из CSV
    if csv_path.exists():
        try:
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    voices.append({
                        "voice_id": row.get("Voice ID", ""),
                        "name": row.get("Имя голоса", row.get("Name", "")),
                        "gender": row.get("Пол", row.get("Gender", "")),
                        "description": row.get("Описание", row.get("Description", "")),
                        "age": row.get("Возраст", row.get("Age", ""))
                    })
            return voices
        except Exception as e:
            print(f"⚠️  Ошибка при загрузке библиотеки голосов: {e}")
    
    return []


def find_voice_by_name(name: str):
    """Находит голос по имени (регистронезависимый поиск)."""
    voices = load_voice_library()
    name_lower = name.lower()
    
    for voice in voices:
        if voice.get("name", "").lower() == name_lower:
            return voice
    
    # Частичное совпадение
    for voice in voices:
        if name_lower in voice.get("name", "").lower():
            return voice
    
    return None


def list_voices(filter_gender=None, filter_age=None):
    """Выводит список доступных голосов."""
    voices = load_voice_library()
    
    if not voices:
        print("⚠️  Библиотека голосов не найдена")
        return
    
    print("=" * 70)
    print("ДОСТУПНЫЕ ГОЛОСА ELEVENLABS")
    print("=" * 70)
    print()
    
    filtered = voices
    if filter_gender:
        filtered = [v for v in filtered if v.get("gender", "").lower() == filter_gender.lower()]
    if filter_age:
        filtered = [v for v in filtered if filter_age.lower() in v.get("age", "").lower()]
    
    if not filtered:
        print("❌ Голоса не найдены с указанными фильтрами")
        return
    
    for i, voice in enumerate(filtered, 1):
        voice_id = voice.get("voice_id", "N/A")
        name = voice.get("name", "N/A")
        gender = voice.get("gender", "N/A")
        age = voice.get("age", "N/A")
        description = voice.get("description", "")
        
        print(f"{i:2d}. {name}")
        print(f"    Voice ID: {voice_id}")
        print(f"    Пол: {gender}, Возраст: {age}")
        if description:
            print(f"    Описание: {description}")
        print()
    
    print("=" * 70)
    print(f"Всего голосов: {len(filtered)}")
    print()
    print("💡 Использование:")
    print("   python workflow/main.py --text '...' --photo ... --voice-id <Voice ID>")
    print("   python workflow/main.py --text '...' --photo ... --voice-name <Имя голоса>")
    print("=" * 70)



