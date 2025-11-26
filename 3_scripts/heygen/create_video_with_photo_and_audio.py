"""
Полный workflow: Создание видео с аватаром из фото и озвучкой

Шаги:
1. Создать аватар из фото (или использовать существующий)
2. Сгенерировать озвучку из текста (или использовать существующий аудио файл)
3. Загрузить аудио в HeyGen
4. Сгенерировать видео с аватаром и аудио
5. Дождаться готовности видео
"""
import os
import sys
import argparse
import requests
from pathlib import Path
from dotenv import load_dotenv
import time

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Загружаем .env
env_path = Path(__file__).parent.parent / "config" / ".env"
load_dotenv(env_path)

# Импорты из других модулей
# Добавляем родительскую папку (3_scripts) в путь для импорта модулей
script_dir = Path(__file__).resolve().parent.parent  # 3_scripts/
if str(script_dir) not in sys.path:
    sys.path.insert(0, str(script_dir))

from core.generate_audio import generate_audio_with_elevenlabs
from core.generate_heygen_video import (
    upload_audio_file,
    check_video_status
)
# Импортируем функцию для генерации видео с talking photo
import sys
from pathlib import Path
heygen_dir = Path(__file__).parent
if str(heygen_dir) not in sys.path:
    sys.path.insert(0, str(heygen_dir))
from generate_video import generate_video as generate_video_with_talking_photo

# Импортируем функцию создания аватара из текущей папки
import importlib.util
avatar_module_path = Path(__file__).resolve().parent / "create_heygen_avatar_from_photo.py"
spec = importlib.util.spec_from_file_location("create_heygen_avatar_from_photo", avatar_module_path)
avatar_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(avatar_module)
create_avatar_from_photo = avatar_module.create_avatar_from_photo

def main():
    parser = argparse.ArgumentParser(
        description='Создание видео с аватаром из фото и озвучкой',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:

1. Полный workflow (фото + текст):
   python create_video_with_photo_and_audio.py --photo photos/person.jpg --text "Ваш текст"

2. С существующим аватаром и новым текстом:
   python create_video_with_photo_and_audio.py --avatar-id <id> --text "Ваш текст"

3. С существующим аудио файлом:
   python create_video_with_photo_and_audio.py --photo photos/person.jpg --audio output/audio.mp3

4. Полный workflow с указанием имени:
   python create_video_with_photo_and_audio.py --photo photos/person.jpg --text "Текст" --name "Мое видео"
        """
    )
    
    # Входные данные
    parser.add_argument('--photo', type=str,
                       help='Путь к фотографии для создания аватара')
    parser.add_argument('--avatar-id', type=str,
                       help='ID существующего аватара (если не указан --photo)')
    parser.add_argument('--text', type=str,
                       help='Текст для озвучки (если не указан --audio)')
    parser.add_argument('--text-file', type=str,
                       help='Файл с текстом для озвучки')
    parser.add_argument('--audio', type=str,
                       help='Путь к существующему аудио файлу (если не указан --text)')
    
    # Настройки
    parser.add_argument('--name', type=str,
                       help='Имя для аватара и видео (по умолчанию: из имени фото или "video")')
    parser.add_argument('--output', type=str, default='./output',
                       help='Папка для сохранения файлов (по умолчанию: ./output)')
    parser.add_argument('--wait-timeout', type=int, default=15,
                       help='Максимальное время ожидания видео в минутах (по умолчанию: 15)')
    
    args = parser.parse_args()
    
    # Проверяем креды
    heygen_api_key = os.environ.get("HEYGEN_API_KEY")
    elevenlabs_api_key = os.environ.get("ELEVENLABS_API_KEY")
    elevenlabs_voice_id = os.environ.get("ELEVENLABS_VOICE_ID")
    
    if not heygen_api_key:
        print("❌ ОШИБКА: HEYGEN_API_KEY не найден в config/.env")
        return
    
    if not elevenlabs_api_key or not elevenlabs_voice_id:
        if args.text or args.text_file:
            print("❌ ОШИБКА: ELEVENLABS_API_KEY или ELEVENLABS_VOICE_ID не найдены")
            print("   Они нужны для генерации озвучки из текста")
            return
    
    print("="*70)
    print("СОЗДАНИЕ ВИДЕО С АВАТАРОМ И ОЗВУЧКОЙ")
    print("="*70)
    print()
    
    # Шаг 1: Загрузка фото или использование существующего аватара
    image_asset_id = None
    avatar_id = None  # Для обычных аватаров (если используется --avatar-id)
    
    if args.photo:
        print("📸 ШАГ 1: Загрузка фотографии в HeyGen...")
        print("-"*70)
        print("ℹ️  Фото будет загружено как asset для использования в talking photo")
        print()
        
        photo_path = Path(args.photo)
        if not photo_path.exists():
            print(f"❌ Файл не найден: {args.photo}")
            return
        
        avatar_name = args.name or photo_path.stem
        result = create_avatar_from_photo(heygen_api_key, str(photo_path), avatar_name)
        
        if not result.get("success"):
            error_msg = result.get('error', 'Неизвестная ошибка')
            print(f"❌ Ошибка загрузки фото:")
            print(f"   {error_msg}")
            if result.get("note"):
                print(f"\n{result['note']}")
            return
        
        image_asset_id = result.get("image_asset_id")
        if not image_asset_id:
            print("❌ ОШИБКА: image_asset_id не найден в результате")
            print(f"Результат: {result}")
            return
        
        print(f"✅ Фото загружено! Image Asset ID: {image_asset_id}")
        print()
    elif args.avatar_id:
        # Используем существующий обычный аватар (не talking photo)
        avatar_id = args.avatar_id
        print(f"📸 Используем существующий аватар: {avatar_id}")
        print("ℹ️  Примечание: Используется обычный аватар, не talking photo")
        print()
    else:
        print("❌ ОШИБКА: Не указан --photo или --avatar-id")
        parser.print_help()
        return
    
    # Шаг 2: Генерация или получение аудио
    audio_path = None
    if args.audio:
        print("🎵 ШАГ 2: Использование существующего аудио...")
        print("-"*70)
        audio_path = Path(args.audio)
        if not audio_path.exists():
            print(f"❌ Файл не найден: {args.audio}")
            return
        print(f"✅ Аудио файл найден: {audio_path}")
        print()
    elif args.text or args.text_file:
        print("🎵 ШАГ 2: Генерация озвучки из текста...")
        print("-"*70)
        
        # Получаем текст
        text = None
        if args.text:
            text = args.text
        elif args.text_file:
            text_file = Path(args.text_file)
            if not text_file.exists():
                print(f"❌ Файл не найден: {args.text_file}")
                return
            with open(text_file, 'r', encoding='utf-8') as f:
                text = f.read()
        
        if not text or not text.strip():
            print("❌ Текст пустой")
            return
        
        print(f"Текст: {text[:100]}{'...' if len(text) > 100 else ''}")
        print(f"Длина: {len(text)} символов")
        print()
        
        # Генерируем аудио
        audio_name = args.name or "voiceover"
        audio_path = generate_audio_with_elevenlabs(
            script_text=text,
            output_dir=args.output,
            audio_title=audio_name,
            enable_audio_cutting=False
        )
        
        if not audio_path:
            print("❌ Ошибка генерации аудио")
            return
        
        audio_path = Path(audio_path)
        print(f"✅ Аудио создано: {audio_path}")
        print()
    else:
        print("❌ ОШИБКА: Не указан --text, --text-file или --audio")
        parser.print_help()
        return
    
    # Шаг 3: Загрузка аудио в HeyGen
    print("📤 ШАГ 3: Загрузка аудио в HeyGen...")
    print("-"*70)
    audio_asset_id = upload_audio_file(heygen_api_key, str(audio_path))
    
    if not audio_asset_id:
        print("❌ Ошибка загрузки аудио")
        return
    
    print(f"✅ Аудио загружено! Asset ID: {audio_asset_id}")
    print()
    
    # Шаг 4: Генерация видео
    print("🎬 ШАГ 4: Генерация видео...")
    print("-"*70)
    
    # Используем разные функции в зависимости от типа (talking photo или обычный аватар)
    if image_asset_id:
        # Генерация видео с talking photo
        print(f"   Используем talking photo с image_asset_id: {image_asset_id}")
        print(f"   Аудио asset_id: {audio_asset_id}")
        print()
        
        # Импортируем API ключ для функции generate_video
        # Функция generate_video использует глобальный API_KEY, нужно передать через параметры
        # Но функция не принимает api_key, использует глобальный
        # Нужно использовать прямой вызов API или обновить функцию
        
        # Используем прямой вызов API для talking photo
        # Пробуем разные варианты формата, так как API может требовать разные структуры
        url = "https://api.heygen.com/v2/video/generate"
        headers = {
            "X-Api-Key": heygen_api_key,
            "Content-Type": "application/json"
        }
        
        # Пробуем разные форматы payload
        formats_to_try = [
            # Формат 1: Вложенная структура с talking_photo_id (используем image_asset_id)
            {
                "video_inputs": [{
                    "character": {
                        "type": "talking_photo",
                        "talking_photo": {
                            "talking_photo_id": image_asset_id
                        }
                    },
                    "voice": {
                        "type": "audio",
                        "audio_asset_id": audio_asset_id
                    },
                    "background": {
                        "type": "image",
                        "image_asset_id": image_asset_id
                    }
                }],
                "test": False,
                "dimension": {"width": 720, "height": 1280},
                "video_type": "vertical"
            },
            # Формат 2: Вложенная структура с image_asset_id
            {
                "video_inputs": [{
                    "character": {
                        "type": "talking_photo",
                        "talking_photo": {
                            "image_asset_id": image_asset_id
                        }
                    },
                    "voice": {
                        "type": "audio",
                        "audio_asset_id": audio_asset_id
                    },
                    "background": {
                        "type": "image",
                        "image_asset_id": image_asset_id
                    }
                }],
                "test": False,
                "dimension": {"width": 720, "height": 1280},
                "video_type": "vertical"
            },
            # Формат 3: Плоская структура с talking_photo_id
            {
                "video_inputs": [{
                    "character": {
                        "type": "talking_photo",
                        "talking_photo_id": image_asset_id
                    },
                    "voice": {
                        "type": "audio",
                        "audio_asset_id": audio_asset_id
                    },
                    "background": {
                        "type": "image",
                        "image_asset_id": image_asset_id
                    }
                }],
                "test": False,
                "dimension": {"width": 720, "height": 1280},
                "video_type": "vertical"
            },
            # Формат 4: Плоская структура с image_asset_id
            {
                "video_inputs": [{
                    "character": {
                        "type": "talking_photo",
                        "image_asset_id": image_asset_id
                    },
                    "voice": {
                        "type": "audio",
                        "audio_asset_id": audio_asset_id
                    },
                    "background": {
                        "type": "color",
                        "value": "#000000"
                    }
                }],
                "test": False,
                "dimension": {"width": 720, "height": 1280},
                "video_type": "vertical"
            }
        ]
        
        print("📤 Отправляю запрос на генерацию видео...")
        video_id = None
        last_error = None
        
        for i, payload in enumerate(formats_to_try, 1):
            print(f"   Попытка {i}/{len(formats_to_try)}: {list(payload['video_inputs'][0]['character'].keys())}...")
            response = requests.post(url, headers=headers, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                video_id = result.get("data", {}).get("video_id")
                if video_id:
                    print(f"✅ Генерация видео запущена! Video ID: {video_id}")
                    break
                else:
                    print(f"   ⚠️  video_id не найден в ответе")
            else:
                print(f"   ⚠️  Ошибка {response.status_code}: {response.text[:200]}")
                last_error = response
        
        if not video_id:
            print(f"\n❌ Все форматы не сработали")
            if last_error:
                print(f"Последняя ошибка: {last_error.status_code}")
                print(f"Ответ: {last_error.text}")
            print("\n💡 Возможные решения:")
            print("   1. Проверьте, что image_asset_id корректен")
            print("   2. Попробуйте загрузить изображение заново")
            print("   3. Используйте готовый аватар с --avatar-id")
            return
    elif avatar_id:
        # Генерация видео с обычным аватаром
        from core.generate_heygen_video import generate_video_with_multiple_avatars
        print(f"   Используем обычный аватар: {avatar_id}")
        print(f"   Аудио asset_id: {audio_asset_id}")
        print()
        
        video_id = generate_video_with_multiple_avatars(
            api_key=heygen_api_key,
            avatar_ids=[avatar_id],
            audio_asset_ids=[audio_asset_id]
        )
        
        if not video_id:
            print("❌ Ошибка генерации видео")
            return
        
        print(f"✅ Генерация видео запущена! Video ID: {video_id}")
    else:
        print("❌ ОШИБКА: Не указан image_asset_id или avatar_id")
        return
    
    print()
    
    # Шаг 5: Ожидание готовности видео
    print("⏳ ШАГ 5: Ожидание готовности видео...")
    print("-"*70)
    print(f"Это может занять 5-15 минут. Ожидаем максимум {args.wait_timeout} минут...")
    print()
    
    video_url = check_video_status(
        api_key=heygen_api_key,
        video_id=video_id,
        max_wait_minutes=args.wait_timeout
    )
    
    print()
    print("="*70)
    if video_url:
        print("✅ УСПЕХ! ВИДЕО ГОТОВО!")
        print("="*70)
        print(f"🎬 Video URL: {video_url}")
        print()
        print("💡 Следующие шаги:")
        print("   1. Скачайте видео по ссылке выше")
        print("   2. Используйте видео в вашем проекте")
        print("="*70)
        
        # Сохраняем информацию о видео
        video_info_path = Path(args.output) / "video_info.txt"
        with open(video_info_path, 'w', encoding='utf-8') as f:
            f.write(f"Video URL: {video_url}\n")
            f.write(f"Video ID: {video_id}\n")
            f.write(f"Avatar ID: {avatar_id}\n")
            f.write(f"Audio Asset ID: {audio_asset_id}\n")
            f.write(f"Audio File: {audio_path}\n")
            f.write(f"Created: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        print(f"📄 Информация о видео сохранена в: {video_info_path}")
    else:
        print("❌ ОШИБКА: Видео не было создано или превышено время ожидания")
        print("="*70)
        print("💡 Рекомендации:")
        print("   1. Проверьте статус видео на сайте HeyGen")
        print("   2. Попробуйте запустить снова с большим --wait-timeout")
        print("   3. Проверьте баланс аккаунта HeyGen")
        print("="*70)

if __name__ == "__main__":
    main()

