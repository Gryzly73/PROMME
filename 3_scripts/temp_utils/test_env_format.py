"""
Тест формата значений в .env файле

Проверяет, как python-dotenv обрабатывает значения с кавычками и без
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def test_env_format():
    """Тестирует различные форматы значений в .env"""
    print("="*70)
    print("ТЕСТ ФОРМАТА ЗНАЧЕНИЙ В .ENV ФАЙЛЕ")
    print("="*70)
    print()
    
    # Загружаем реальный .env
    env_path = Path(__file__).parent / "config" / ".env"
    
    if not env_path.exists():
        print("❌ Файл config/.env не найден")
        return
    
    print("📄 Чтение файла config/.env...")
    print()
    
    # Читаем файл напрямую для анализа
    with open(env_path, 'r', encoding='utf-8') as f:
        env_content = f.read()
    
    # Ищем строку с ELEVENLABS_API_KEY
    api_key_line = None
    for line in env_content.split('\n'):
        if line.strip().startswith('ELEVENLABS_API_KEY='):
            api_key_line = line.strip()
            break
    
    if not api_key_line:
        print("❌ Строка ELEVENLABS_API_KEY не найдена в файле")
        return
    
    print("📋 Найденная строка в .env файле:")
    print(f"   {api_key_line}")
    print()
    
    # Анализируем формат
    print("="*70)
    print("АНАЛИЗ ФОРМАТА")
    print("="*70)
    print()
    
    if api_key_line.startswith('ELEVENLABS_API_KEY="') and api_key_line.endswith('"'):
        print("✅ Формат: С двойными кавычками")
        print("   ELEVENLABS_API_KEY=\"значение\"")
        print()
        print("💡 Это ПРАВИЛЬНО, но кавычки не обязательны")
        print("   python-dotenv автоматически удалит кавычки при чтении")
    elif api_key_line.startswith("ELEVENLABS_API_KEY='") and api_key_line.endswith("'"):
        print("✅ Формат: С одинарными кавычками")
        print("   ELEVENLABS_API_KEY='значение'")
        print()
        print("💡 Это ПРАВИЛЬНО, но кавычки не обязательны")
        print("   python-dotenv автоматически удалит кавычки при чтении")
    elif '=' in api_key_line:
        value = api_key_line.split('=', 1)[1]
        if value.startswith('"') or value.startswith("'"):
            print("⚠️  Формат: С кавычками (частично)")
            print("   Возможно, кавычки только в начале или конце")
        else:
            print("✅ Формат: Без кавычек")
            print("   ELEVENLABS_API_KEY=значение")
            print()
            print("💡 Это ПРАВИЛЬНО и РЕКОМЕНДУЕТСЯ")
            print("   Кавычки не нужны, если значение не содержит пробелов")
    
    print()
    print("="*70)
    print("ЧТО ЗАГРУЖАЕТ PYTHON-DOTENV")
    print("="*70)
    print()
    
    # Загружаем через dotenv
    load_dotenv(env_path)
    loaded_key = os.environ.get("ELEVENLABS_API_KEY")
    
    if loaded_key:
        print("✅ Значение успешно загружено")
        print(f"   Длина: {len(loaded_key)} символов")
        print(f"   Начало: {loaded_key[:20]}...")
        print(f"   Конец: ...{loaded_key[-5:]}")
        print()
        
        # Проверяем, есть ли кавычки в загруженном значении
        if loaded_key.startswith('"') and loaded_key.endswith('"'):
            print("⚠️  ВНИМАНИЕ: Загруженное значение содержит двойные кавычки!")
            print("   Это может быть проблемой")
            print("   Рекомендуется убрать кавычки из .env файла")
        elif loaded_key.startswith("'") and loaded_key.endswith("'"):
            print("⚠️  ВНИМАНИЕ: Загруженное значение содержит одинарные кавычки!")
            print("   Это может быть проблемой")
            print("   Рекомендуется убрать кавычки из .env файла")
        else:
            print("✅ Значение загружено корректно (без кавычек)")
    else:
        print("❌ Значение не загружено")
        print("   Проверьте формат в .env файле")
    
    print()
    print("="*70)
    print("РЕКОМЕНДАЦИИ")
    print("="*70)
    print()
    print("📝 ПРАВИЛЬНЫЙ ФОРМАТ (рекомендуется):")
    print("   ELEVENLABS_API_KEY=sk_23a457f6164d0ccc05dee554ddf7e1acce23944e459a38a1")
    print()
    print("📝 С КАВЫЧКАМИ (тоже работает, но не обязательно):")
    print("   ELEVENLABS_API_KEY=\"sk_23a457f6164d0ccc05dee554ddf7e1acce23944e459a38a1\"")
    print()
    print("❌ НЕПРАВИЛЬНО (с пробелами):")
    print("   ELEVENLABS_API_KEY = sk_23a457f6164d0ccc05dee554ddf7e1acce23944e459a38a1")
    print("   (пробелы вокруг = могут вызвать проблемы)")
    print()
    print("💡 ВАЖНО:")
    print("   • Кавычки НЕ обязательны")
    print("   • Без кавычек - проще и надежнее")
    print("   • Если используете кавычки - убедитесь, что они парные")
    print("   • НЕ используйте пробелы вокруг знака =")
    print("   • Убедитесь, что нет пробелов в начале/конце значения")

if __name__ == "__main__":
    test_env_format()

