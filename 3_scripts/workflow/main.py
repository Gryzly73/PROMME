"""
Главный скрипт для запуска полного workflow создания видео.

Использование:
    python workflow/main.py --text "Ваш текст" --photo driver.jpg
    python workflow/main.py --text-file examples/driver.txt --photo driver.jpg --output final_video.mp4

Примеры:
    # Базовое использование
    python workflow/main.py --text "Привет! Это тестовое видео." --photo driver.jpg
    
    # Из файла с текстом
    python workflow/main.py --text-file examples/driver.txt --photo driver.jpg
    
    # С настройками
    python workflow/main.py --text-file examples/driver.txt --photo driver.jpg --output my_video.mp4 --duration 15
"""

import sys
import os
import argparse
import importlib.util
from pathlib import Path
from datetime import datetime

# Добавляем родительскую папку в путь для импортов
script_dir = Path(__file__).resolve().parent.parent
if str(script_dir) not in sys.path:
    sys.path.insert(0, str(script_dir))

# Импорты из существующих модулей
from core.generate_audio import generate_audio_with_elevenlabs
from alternatives.d_id_generate import (
    upload_file_to_did,
    generate_video_did,
    check_video_status,
    download_video,
    D_ID_BASE
)
# Импорт утилит для работы с голосами
voice_utils_path = script_dir / "workflow" / "voice_utils.py"
spec = importlib.util.spec_from_file_location("voice_utils", voice_utils_path)
voice_utils = importlib.util.module_from_spec(spec)
spec.loader.exec_module(voice_utils)
load_voice_library = voice_utils.load_voice_library
find_voice_by_name = voice_utils.find_voice_by_name
list_voices = voice_utils.list_voices

# Импортируем функции из скриптов
# Импорт animate_photo_ken_burns
animate_module_path = script_dir / "animate_photo_ken_burns.py"
spec = importlib.util.spec_from_file_location("animate_photo_ken_burns", animate_module_path)
animate_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(animate_module)
animate_photo = animate_module.animate_photo

# Импорт composite_avatar_on_animated_photo
composite_module_path = script_dir / "composite_avatar_on_animated_photo.py"
spec = importlib.util.spec_from_file_location("composite_avatar_on_animated_photo", composite_module_path)
composite_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(composite_module)
composite_avatar_on_background = composite_module.composite_avatar_on_background

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')


def load_text_from_file(file_path: str) -> str:
    """Загружает текст из файла."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    except Exception as e:
        print(f"❌ Ошибка при чтении файла {file_path}: {e}")
        sys.exit(1)


def run_full_workflow(
    text: str,
    photo_path: str,
    output_path: str = None,
    audio_output_dir: str = "./output",
    duration: float = None,
    trim_audio: bool = False,
    prepare_image: bool = False,
    resolution: str = None,
    background: str = None,
    ken_burns_zoom: float = 0.1,
    ken_burns_pan_x: float = 20,
    ken_burns_pan_y: float = -10,
    camera_shake: float = 2.0,
    voice_id: str = None,
    voice_name: str = None
):
    """
    Запускает полный workflow создания видео.
    
    Args:
        text: Текст для озвучки
        photo_path: Путь к фото
        output_path: Путь для финального видео (опционально)
        audio_output_dir: Папка для сохранения аудио
        duration: Длительность видео (если None - определяется автоматически)
        trim_audio: Обрезать аудио в 2 раза
        prepare_image: Подготовить изображение для 9:16
        resolution: Разрешение видео для D-ID (например, "720x1280")
        background: Тип фона для D-ID ("original", "color", "blur", "transparent")
        ken_burns_zoom: Величина zoom для Кен-Бёрнс
        ken_burns_pan_x: Горизонтальное смещение для Кен-Бёрнс
        ken_burns_pan_y: Вертикальное смещение для Кен-Бёрнс
        camera_shake: Интенсивность движения камеры
    """
    print("=" * 70)
    print("ПОЛНЫЙ WORKFLOW СОЗДАНИЯ ВИДЕО")
    print("=" * 70)
    print()
    
    # Проверяем наличие необходимых API ключей
    import os
    from dotenv import load_dotenv
    
    env_path = script_dir / "config" / ".env"
    if env_path.exists():
        load_dotenv(env_path)
    
    elevenlabs_key = os.environ.get("ELEVENLABS_API_KEY")
    default_voice_id = os.environ.get("ELEVENLABS_VOICE_ID")
    did_key = os.environ.get("D_ID_API_KEY")
    
    if not elevenlabs_key:
        print("❌ Ошибка: ELEVENLABS_API_KEY должен быть установлен")
        print("   Добавьте его в config/.env")
        sys.exit(1)
    
    # Определяем voice_id
    selected_voice_id = voice_id
    
    # Если указано имя голоса, ищем его ID
    if voice_name and not selected_voice_id:
        voice_info = find_voice_by_name(voice_name)
        if voice_info:
            selected_voice_id = voice_info.get("voice_id")
            print(f"✅ Найден голос: {voice_info.get('name')} (ID: {selected_voice_id})")
        else:
            print(f"❌ Голос '{voice_name}' не найден в библиотеке")
            print("💡 Используйте --list-voices для просмотра доступных голосов")
            sys.exit(1)
    
    # Если voice_id не указан, используем из окружения
    if not selected_voice_id:
        selected_voice_id = default_voice_id
        if not selected_voice_id:
            print("❌ Ошибка: Voice ID не указан")
            print("   Укажите --voice-id или --voice-name, или установите ELEVENLABS_VOICE_ID в config/.env")
            sys.exit(1)
    
    if not did_key:
        print("❌ Ошибка: D_ID_API_KEY должен быть установлен")
        print("   Добавьте его в config/.env")
        sys.exit(1)
    
    # Проверяем наличие фото (пробуем разные пути)
    if not os.path.exists(photo_path):
        # Пробуем относительный путь от script_dir
        alt_path = script_dir / photo_path
        if alt_path.exists():
            photo_path = str(alt_path)
        else:
            print(f"❌ Фото не найдено: {photo_path}")
            print(f"   Искали также: {alt_path}")
            sys.exit(1)
    
    # Преобразуем в абсолютный путь
    photo_path = os.path.abspath(photo_path)
    
    # Создаем временную папку для промежуточных файлов
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    workflow_dir = Path(__file__).resolve().parent
    temp_dir = workflow_dir / "temp" / timestamp
    temp_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        # ==========================================
        # ЭТАП 1: Генерация аудио из текста
        # ==========================================
        print("🎵 ЭТАП 1: Генерация аудио из текста")
        print("-" * 70)
        
        audio_title = f"workflow_{timestamp}"
        audio_path = generate_audio_with_elevenlabs(
            script_text=text,
            output_dir=str(audio_output_dir),
            audio_title=audio_title,
            enable_audio_cutting=False,
            voice_id=selected_voice_id
        )
        
        if not audio_path:
            print("❌ Не удалось создать аудио")
            sys.exit(1)
        
        print(f"✅ Аудио создано: {audio_path}")
        print()
        
        # Обрезаем аудио если нужно
        if trim_audio:
            print("✂️  Обрезка аудио в 2 раза...")
            try:
                from alternatives.d_id_generate import trim_audio_half
                audio_path = trim_audio_half(audio_path)
                print(f"✅ Аудио обрезано: {audio_path}")
                print()
            except Exception as e:
                print(f"⚠️  Не удалось обрезать аудио: {e}")
                print()
        
        # Получаем длительность аудио
        if duration is None:
            try:
                from moviepy.editor import AudioFileClip
                audio_clip = AudioFileClip(audio_path)
                duration = audio_clip.duration
                audio_clip.close()
            except:
                # Примерная оценка: 10 символов в секунду для русского
                duration = len(text) / 10
        
        print(f"⏱️  Длительность аудио: {duration:.2f} сек")
        print()
        
        # ==========================================
        # ЭТАП 2: Генерация видео с аватаром (D-ID)
        # ==========================================
        print("🎬 ЭТАП 2: Генерация видео с аватаром через D-ID")
        print("-" * 70)
        
        # Подготавливаем изображение если нужно
        processed_photo_path = photo_path
        if prepare_image:
            print("🖼️  Подготовка изображения для формата 9:16...")
            try:
                from alternatives.d_id_generate import prepare_image_for_portrait
                processed_photo_path = prepare_image_for_portrait(
                    photo_path,
                    crop_mode="smart",
                    add_padding=True,
                    face_position="top"
                )
                print(f"✅ Изображение подготовлено: {processed_photo_path}")
                print()
            except Exception as e:
                print(f"⚠️  Не удалось подготовить изображение: {e}")
                print("   Используем исходное фото")
                print()
        
        # Загружаем файлы на хостинг
        print("📤 Загрузка файлов на хостинг...")
        # Проверяем, что пути абсолютные
        if not os.path.isabs(processed_photo_path):
            processed_photo_path = os.path.abspath(processed_photo_path)
        if not os.path.isabs(audio_path):
            audio_path = os.path.abspath(audio_path)
        
        photo_url = upload_file_to_did(processed_photo_path, did_key)
        audio_url = upload_file_to_did(audio_path, did_key)
        
        print(f"✅ Фото загружено: {photo_url[:80]}...")
        print(f"✅ Аудио загружено: {audio_url[:80]}...")
        print()
        
        # Генерируем видео
        print("🎥 Генерация видео через D-ID API...")
        result = generate_video_did(
            photo_url,
            audio_url,
            did_key,
            resolution=resolution,
            background=background,
            preset=None
        )
        
        talk_id = result.get("id")
        if not talk_id:
            print(f"❌ Ошибка: talk_id не найден в ответе")
            print(f"Response: {result}")
            sys.exit(1)
        
        print(f"✅ Генерация начата! Talk ID: {talk_id}")
        print()
        
        # Ждем готовности видео
        print("⏳ Ожидание готовности видео...")
        final_result = check_video_status(talk_id, did_key, max_wait_minutes=10)
        
        if not final_result or final_result.get("status") != "done":
            print("❌ Видео не готово или произошла ошибка")
            sys.exit(1)
        
        video_url = final_result.get("result_url")
        if not video_url:
            print("❌ URL видео не найден в ответе")
            sys.exit(1)
        
        # Скачиваем видео
        avatar_video_path = str(temp_dir / "avatar_video.mp4")
        print(f"💾 Скачивание видео...")
        download_video(video_url, avatar_video_path)
        print(f"✅ Видео с аватаром сохранено: {avatar_video_path}")
        print()
        
        # ==========================================
        # ЭТАП 3: Создание анимированного фона
        # ==========================================
        print("🎨 ЭТАП 3: Создание анимированного фона")
        print("-" * 70)
        
        background_video_path = str(temp_dir / "animated_background.mp4")
        
        animate_photo(
            photo_path=photo_path,
            output_path=background_video_path,
            duration=duration,
            audio_path=audio_path,
            ken_burns_zoom=ken_burns_zoom,
            ken_burns_pan_x=ken_burns_pan_x,
            ken_burns_pan_y=ken_burns_pan_y,
            camera_shake_intensity=camera_shake,
            fps=30
        )
        
        print(f"✅ Анимированный фон создан: {background_video_path}")
        print()
        
        # ==========================================
        # ЭТАП 4: Композитинг финального видео
        # ==========================================
        print("🎬 ЭТАП 4: Композитинг финального видео")
        print("-" * 70)
        
        if output_path is None:
            output_path = f"final_video_{timestamp}.mp4"
        
        composite_avatar_on_background(
            avatar_video_path=avatar_video_path,
            background_video_path=background_video_path,
            output_path=output_path,
            feather_size=40,  # Увеличенный размер для плавных переходов
            expand_factor=2.2,  # Для захвата головы + прически
            ken_burns_zoom=ken_burns_zoom,
            ken_burns_pan_x=ken_burns_pan_x,
            ken_burns_pan_y=ken_burns_pan_y
        )
        
        print()
        print("=" * 70)
        print("✅ WORKFLOW ЗАВЕРШЕН УСПЕШНО!")
        print("=" * 70)
        print(f"📁 Финальное видео: {os.path.abspath(output_path)}")
        print()
        print("💡 Промежуточные файлы сохранены в:")
        print(f"   {temp_dir}")
        print("=" * 70)
        
        return output_path
        
    except Exception as e:
        print()
        print("=" * 70)
        print(f"❌ ОШИБКА В WORKFLOW: {e}")
        print("=" * 70)
        import traceback
        traceback.print_exc()
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='Полный workflow создания видео с говорящим аватаром на анимированном фоне',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:

1. Просмотр доступных голосов:
   python workflow/main.py --list-voices

2. Базовое использование:
   python workflow/main.py --text "Привет! Это тестовое видео." --photo driver.jpg

3. С выбором голоса по имени:
   python workflow/main.py --text "Привет!" --photo driver.jpg --voice-name Sarah

4. С выбором голоса по ID:
   python workflow/main.py --text "Привет!" --photo driver.jpg --voice-id EXAVITQu4vr4xnSDxMaL

5. Из файла с текстом:
   python workflow/main.py --text-file examples/driver.txt --photo driver.jpg

6. С настройками:
   python workflow/main.py --text-file examples/driver.txt --photo driver.jpg \\
       --output my_video.mp4 --duration 15 --trim-audio --voice-name Sarah

7. Вертикальное видео 9:16:
   python workflow/main.py --text-file examples/driver.txt --photo driver.jpg \\
       --prepare-image --resolution 720x1280 --background original --voice-name Laura
        """
    )
    
    # Специальный параметр для списка голосов (должен быть первым)
    parser.add_argument('--list-voices', action='store_true', help='Показать список доступных голосов и выйти')
    
    # Группа для текста
    text_group = parser.add_mutually_exclusive_group(required=False)
    text_group.add_argument('--text', type=str, help='Текст для озвучки')
    text_group.add_argument('--text-file', type=str, help='Путь к файлу с текстом')
    
    # Параметры для выбора голоса
    voice_group = parser.add_mutually_exclusive_group(required=False)
    voice_group.add_argument('--voice-id', type=str, help='Voice ID ElevenLabs (например: EXAVITQu4vr4xnSDxMaL)')
    voice_group.add_argument('--voice-name', type=str, help='Имя голоса из библиотеки (например: Sarah)')
    
    # Обязательные параметры
    parser.add_argument('--photo', type=str, help='Путь к фото (обязательно, если не используется --list-voices)')
    
    # Опциональные параметры
    parser.add_argument('--output', type=str, help='Путь для финального видео (по умолчанию: final_video_TIMESTAMP.mp4)')
    parser.add_argument('--audio-output', type=str, default='./output', help='Папка для сохранения аудио (по умолчанию: ./output)')
    parser.add_argument('--duration', type=float, help='Длительность видео в секундах (по умолчанию: определяется из аудио)')
    
    # Параметры для D-ID
    parser.add_argument('--trim-audio', action='store_true', help='Обрезать аудио в 2 раза перед генерацией')
    parser.add_argument('--prepare-image', action='store_true', help='Подготовить изображение для формата 9:16')
    parser.add_argument('--resolution', type=str, help='Разрешение видео для D-ID (например: 720x1280)')
    parser.add_argument('--background', type=str, help='Тип фона для D-ID (original/color/blur/transparent или hex-цвет)')
    
    # Параметры для Кен-Бёрнс
    parser.add_argument('--ken-burns-zoom', type=float, default=0.1, help='Величина zoom для Кен-Бёрнс (по умолчанию: 0.1)')
    parser.add_argument('--ken-burns-pan-x', type=float, default=20, help='Горизонтальное смещение для Кен-Бёрнс (по умолчанию: 20)')
    parser.add_argument('--ken-burns-pan-y', type=float, default=-10, help='Вертикальное смещение для Кен-Бёрнс (по умолчанию: -10)')
    parser.add_argument('--camera-shake', type=float, default=2.0, help='Интенсивность движения камеры (по умолчанию: 2.0)')
    
    args = parser.parse_args()
    
    # Если запрошен список голосов, показываем и выходим
    if args.list_voices:
        list_voices()
        sys.exit(0)
    
    # Проверяем обязательные параметры
    if not args.photo:
        parser.error("--photo обязателен (используйте --list-voices для просмотра голосов)")
    
    if not args.text and not args.text_file:
        parser.error("Требуется --text или --text-file (используйте --list-voices для просмотра голосов)")
    
    # Загружаем текст
    if args.text:
        text = args.text
    else:
        # Пробуем разные пути для файла с текстом
        text_file_path = args.text_file
        if not os.path.exists(text_file_path):
            alt_path = script_dir / text_file_path
            if alt_path.exists():
                text_file_path = str(alt_path)
        text = load_text_from_file(text_file_path)
    
    if not text or not text.strip():
        print("❌ Ошибка: Текст пустой")
        sys.exit(1)
    
    # Запускаем workflow
    run_full_workflow(
        text=text,
        photo_path=args.photo,
        output_path=args.output,
        audio_output_dir=args.audio_output,
        duration=args.duration,
        trim_audio=args.trim_audio,
        prepare_image=args.prepare_image,
        resolution=args.resolution,
        background=args.background,
        ken_burns_zoom=args.ken_burns_zoom,
        ken_burns_pan_x=args.ken_burns_pan_x,
        ken_burns_pan_y=args.ken_burns_pan_y,
        camera_shake=args.camera_shake,
        voice_id=args.voice_id,
        voice_name=args.voice_name
    )


if __name__ == "__main__":
    main()

