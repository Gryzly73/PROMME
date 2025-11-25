"""
Ручной выбор голоса ElevenLabs (когда API недоступен)

Если API возвращает 403, используйте этот скрипт для ручного выбора голоса
через веб-интерфейс ElevenLabs.
"""
import os
import sys
import webbrowser
from pathlib import Path
from dotenv import load_dotenv

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Загружаем .env
env_path = Path(__file__).parent.parent.parent / "config" / ".env"
load_dotenv(env_path)

# Известные русские голоса ElevenLabs (обновляйте по необходимости)
KNOWN_RUSSIAN_VOICES = {
    "Анна": {
        "voice_id": "EXAVITQu4vr4xnSDxMaL",
        "description": "Женский голос, нейтральный"
    },
    "Борис": {
        "voice_id": "VR6AewLTigWG4xSOukaG",
        "description": "Мужской голос, нейтральный"
    },
    "Дмитрий": {
        "voice_id": "ThT5KcBeYPX3keUQqHPh",
        "description": "Мужской голос, формальный"
    }
}

def show_instructions():
    """Показывает инструкции по выбору голоса"""
    print("="*70)
    print("РУЧНОЙ ВЫБОР ГОЛОСА ELEVENLABS")
    print("="*70)
    print()
    print("Похоже, что API недоступен (403 Forbidden).")
    print("Используйте веб-интерфейс для выбора голоса.")
    print()
    print("ШАГИ:")
    print("1. Откройте https://elevenlabs.io/app/voice-library")
    print("2. Найдите раздел 'Russian' или используйте поиск")
    print("3. Прослушайте доступные голоса")
    print("4. Нажмите на понравившийся голос")
    print("5. Скопируйте Voice ID (обычно показывается в URL или настройках)")
    print("6. Введите его ниже")
    print()
    print("="*70)

def show_known_voices():
    """Показывает известные русские голоса"""
    print("\n📋 ИЗВЕСТНЫЕ РУССКИЕ ГОЛОСА:")
    print("-"*70)
    for name, info in KNOWN_RUSSIAN_VOICES.items():
        print(f"  • {name}")
        print(f"    ID: {info['voice_id']}")
        print(f"    Описание: {info['description']}")
        print()

def open_voice_library():
    """Открывает веб-интерфейс ElevenLabs"""
    url = "https://elevenlabs.io/app/voice-library"
    print(f"\n🌐 Открываю {url}...")
    webbrowser.open(url)
    print("   Веб-страница должна открыться в браузере")

def save_voice_id(voice_id: str):
    """Сохраняет voice_id в .env файл"""
    env_path = Path(__file__).parent.parent.parent / "config" / ".env"
    
    if not env_path.exists():
        print(f"❌ Файл {env_path} не найден")
        print("   Создайте его на основе config/.env.example")
        return False
    
    # Читаем файл
    with open(env_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Ищем строку с ELEVENLABS_VOICE_ID
    found = False
    new_lines = []
    for line in lines:
        if line.strip().startswith('ELEVENLABS_VOICE_ID='):
            new_lines.append(f"ELEVENLABS_VOICE_ID={voice_id}\n")
            found = True
        else:
            new_lines.append(line)
    
    # Если не нашли, добавляем в конец
    if not found:
        new_lines.append(f"\nELEVENLABS_VOICE_ID={voice_id}\n")
    
    # Записываем обратно
    with open(env_path, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    
    print(f"\n✅ Voice ID сохранен в {env_path}")
    print(f"   ELEVENLABS_VOICE_ID={voice_id}")
    return True

def main():
    show_instructions()
    show_known_voices()
    
    print("="*70)
    print("ВАРИАНТЫ:")
    print("="*70)
    print("1. Использовать известный голос из списка выше")
    print("2. Открыть веб-интерфейс и выбрать вручную")
    print("3. Ввести Voice ID вручную")
    print()
    
    choice = input("Выберите вариант (1/2/3): ").strip()
    
    if choice == "1":
        print("\nДоступные голоса:")
        voices_list = list(KNOWN_RUSSIAN_VOICES.keys())
        for i, name in enumerate(voices_list, 1):
            print(f"{i}. {name} - {KNOWN_RUSSIAN_VOICES[name]['description']}")
        
        try:
            voice_num = int(input(f"\nВыберите голос (1-{len(voices_list)}): "))
            if 1 <= voice_num <= len(voices_list):
                selected_name = voices_list[voice_num - 1]
                voice_id = KNOWN_RUSSIAN_VOICES[selected_name]['voice_id']
                print(f"\n✅ Выбран голос: {selected_name}")
                print(f"   Voice ID: {voice_id}")
                
                if input("\nСохранить в .env? (y/n): ").lower() == 'y':
                    save_voice_id(voice_id)
            else:
                print("❌ Неверный номер")
        except ValueError:
            print("❌ Введите число")
    
    elif choice == "2":
        open_voice_library()
        print("\nПосле выбора голоса в веб-интерфейсе:")
        print("1. Найдите Voice ID (обычно в URL или настройках голоса)")
        print("2. Запустите этот скрипт снова и выберите вариант 3")
        print("3. Или вручную добавьте в config/.env:")
        print("   ELEVENLABS_VOICE_ID=<ваш_voice_id>")
    
    elif choice == "3":
        voice_id = input("\nВведите Voice ID: ").strip()
        if voice_id:
            print(f"\nВы ввели: {voice_id}")
            if input("Сохранить в .env? (y/n): ").lower() == 'y':
                save_voice_id(voice_id)
        else:
            print("❌ Voice ID не может быть пустым")
    
    else:
        print("❌ Неверный выбор")

if __name__ == "__main__":
    main()

