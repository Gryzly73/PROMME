"""
Проверка переменных окружения в .env файле
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Загружаем .env файл
env_path = Path(__file__).parent / "config" / ".env"
load_dotenv(env_path)

# Обязательные переменные
required_vars = {
    "ELEVENLABS_API_KEY": "ElevenLabs API ключ для генерации речи",
    "ELEVENLABS_VOICE_ID": "ID голоса ElevenLabs (русский голос)",
    "HEYGEN_API_KEY": "HeyGen API ключ для генерации видео",
    "HEYGEN_AVATAR_ID_1": "ID первого аватара HeyGen"
}

# Опциональные переменные
optional_vars = {
    "HEYGEN_AVATAR_ID_2": "ID второго аватара (для multi-avatar видео)",
    "ANTHROPIC_API_KEY": "Anthropic Claude API (опционально)",
    "OPENAI_API_KEY": "OpenAI API (опционально)"
}

print("=" * 60)
print("ПРОВЕРКА ПЕРЕМЕННЫХ ОКРУЖЕНИЯ")
print("=" * 60)
print()

# Проверяем обязательные
print("📋 ОБЯЗАТЕЛЬНЫЕ ПЕРЕМЕННЫЕ:")
print("-" * 60)
missing = []
for var, description in required_vars.items():
    value = os.getenv(var)
    if not value or value.startswith("your_") or value == "":
        status = "❌ ОТСУТСТВУЕТ"
        missing.append(var)
    else:
        status = "✅ УСТАНОВЛЕН"
    print(f"{status:12} {var:25} - {description}")

print()
print("📋 ОПЦИОНАЛЬНЫЕ ПЕРЕМЕННЫЕ:")
print("-" * 60)
for var, description in optional_vars.items():
    value = os.getenv(var)
    if not value or value.startswith("your_") or value == "":
        status = "⚪ НЕ УСТАНОВЛЕН"
    else:
        status = "✅ УСТАНОВЛЕН"
    print(f"{status:12} {var:25} - {description}")

print()
print("=" * 60)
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
print("=" * 60)

