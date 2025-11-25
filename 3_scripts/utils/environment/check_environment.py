"""
Проверка переменных окружения и формата .env файла

Проверяет:
1. Наличие обязательных переменных окружения
2. Формат значений в .env файле
3. Корректность загрузки через python-dotenv

Использование:
    python utils/environment/check_environment.py
    python utils/environment/check_environment.py --format-only  # только проверка формата
    python utils/environment/check_environment.py --vars-only   # только проверка переменных
"""
import os
import sys
import argparse
from pathlib import Path
from dotenv import load_dotenv

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Загружаем .env файл
env_path = Path(__file__).parent.parent.parent / "config" / ".env"


# Обязательные переменные
REQUIRED_VARS = {
    "ELEVENLABS_API_KEY": "ElevenLabs API ключ для генерации речи",
    "ELEVENLABS_VOICE_ID": "ID голоса ElevenLabs (русский голос)",
    "HEYGEN_API_KEY": "HeyGen API ключ для генерации видео",
    "HEYGEN_AVATAR_ID_1": "ID первого аватара HeyGen"
}

# Опциональные переменные
OPTIONAL_VARS = {
    "HEYGEN_AVATAR_ID_2": "ID второго аватара (для multi-avatar видео)",
    "ANTHROPIC_API_KEY": "Anthropic Claude API (опционально)",
    "OPENAI_API_KEY": "OpenAI API (опционально)",
    "HEDRA_API_KEY": "Hedra API ключ (опционально)"
}


def check_variables():
    """Проверяет наличие переменных окружения"""
    print("=" * 70)
    print("ПРОВЕРКА ПЕРЕМЕННЫХ ОКРУЖЕНИЯ")
    print("=" * 70)
    print()
    
    # Загружаем .env
    load_dotenv(env_path)
    
    # Проверяем обязательные
    print("📋 ОБЯЗАТЕЛЬНЫЕ ПЕРЕМЕННЫЕ:")
    print("-" * 70)
    missing = []
    for var, description in REQUIRED_VARS.items():
        value = os.getenv(var)
        if not value or value.startswith("your_") or value == "":
            status = "❌ ОТСУТСТВУЕТ"
            missing.append(var)
        else:
            status = "✅ УСТАНОВЛЕН"
        print(f"{status:12} {var:25} - {description}")
    
    print()
    print("📋 ОПЦИОНАЛЬНЫЕ ПЕРЕМЕННЫЕ:")
    print("-" * 70)
    for var, description in OPTIONAL_VARS.items():
        value = os.getenv(var)
        if not value or value.startswith("your_") or value == "":
            status = "⚪ НЕ УСТАНОВЛЕН"
        else:
            status = "✅ УСТАНОВЛЕН"
        print(f"{status:12} {var:25} - {description}")
    
    print()
    print("=" * 70)
    if missing:
        print(f"⚠️  ОТСУТСТВУЮТ {len(missing)} ОБЯЗАТЕЛЬНЫХ ПЕРЕМЕННЫХ:")
        for var in missing:
            print(f"   - {var}")
        print()
        print("💡 Как получить недостающие ключи:")
        print("   1. ELEVENLABS_API_KEY: https://elevenlabs.io/")
        print("   2. ELEVENLABS_VOICE_ID: Запустите python core/get_api_resources.py")
        print("   3. HEYGEN_API_KEY: https://www.heygen.com/")
        print("   4. HEYGEN_AVATAR_ID_1: Запустите python core/get_api_resources.py")
    else:
        print("✅ ВСЕ ОБЯЗАТЕЛЬНЫЕ ПЕРЕМЕННЫЕ УСТАНОВЛЕНЫ!")
    print("=" * 70)
    
    return len(missing) == 0


def check_env_format():
    """Проверяет формат значений в .env файле"""
    print("="*70)
    print("ПРОВЕРКА ФОРМАТА .ENV ФАЙЛА")
    print("="*70)
    print()
    
    if not env_path.exists():
        print("❌ Файл config/.env не найден")
        print(f"   Ожидаемый путь: {env_path}")
        return False
    
    print("📄 Чтение файла config/.env...")
    print()
    
    # Читаем файл напрямую для анализа
    with open(env_path, 'r', encoding='utf-8') as f:
        env_content = f.read()
    
    # Ищем строку с ELEVENLABS_API_KEY (пример)
    api_key_line = None
    for line in env_content.split('\n'):
        if line.strip().startswith('ELEVENLABS_API_KEY='):
            api_key_line = line.strip()
            break
    
    if not api_key_line:
        print("⚠️  Строка ELEVENLABS_API_KEY не найдена в файле")
        print("   (Это нормально, если ключ еще не установлен)")
        return True
    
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
    load_dotenv(env_path, override=True)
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
        print("⚠️  Значение не загружено (возможно, не установлено)")
    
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
    
    return True


def main():
    parser = argparse.ArgumentParser(
        description='Проверка переменных окружения и формата .env файла'
    )
    parser.add_argument(
        '--format-only',
        action='store_true',
        help='Только проверка формата .env файла'
    )
    parser.add_argument(
        '--vars-only',
        action='store_true',
        help='Только проверка переменных окружения'
    )
    
    args = parser.parse_args()
    
    if args.format_only:
        check_env_format()
    elif args.vars_only:
        check_variables()
    else:
        # Проверяем и то, и другое
        print()
        check_variables()
        print()
        print()
        check_env_format()
        print()


if __name__ == "__main__":
    main()

