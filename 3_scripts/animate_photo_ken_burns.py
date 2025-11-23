"""
Оживление фото с эффектом Кен-Бёрнс и легким движением камеры.

Использование:
    python animate_photo_ken_burns.py <photo.jpg> [output.mp4] [--duration SECONDS] [--audio AUDIO.mp3]

Примеры:
    python animate_photo_ken_burns.py driver.jpg
    python animate_photo_ken_burns.py driver.jpg output.mp4 --duration 15
    python animate_photo_ken_burns.py driver.jpg output.mp4 --audio audio.mp3
"""

import sys
import os
import numpy as np
from pathlib import Path
from datetime import datetime
import argparse

try:
    from moviepy.editor import ImageClip, VideoFileClip, CompositeAudioClip, AudioFileClip
    MOVIEPY_AVAILABLE = True
except ImportError:
    MOVIEPY_AVAILABLE = False
    print("⚠️  moviepy не установлен. Установите: pip install moviepy==1.0.3")
    sys.exit(1)

try:
    import cv2
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False
    print("⚠️  opencv-python не установлен. Установите: pip install opencv-python")
    sys.exit(1)


def create_ken_burns_effect(clip, zoom_start=1.0, zoom_end=1.1, pan_x=0, pan_y=0):
    """
    Создает эффект Кен-Бёрнс (zoom + pan) для клипа.
    
    Args:
        clip: ImageClip или VideoClip
        zoom_start: Начальный масштаб (1.0 = 100%)
        zoom_end: Конечный масштаб (1.1 = 110%)
        pan_x: Горизонтальное смещение (пиксели)
        pan_y: Вертикальное смещение (пиксели)
    """
    def make_frame(t):
        # Вычисляем текущий zoom (линейная интерполяция)
        progress = t / clip.duration if clip.duration > 0 else 0
        current_zoom = zoom_start + (zoom_end - zoom_start) * progress
        
        # Вычисляем текущее смещение
        current_pan_x = pan_x * progress
        current_pan_y = pan_y * progress
        
        # Получаем кадр из исходного клипа
        frame = clip.get_frame(t)
        h, w = frame.shape[:2]
        
        # Применяем zoom (обрезаем и масштабируем)
        new_w = int(w / current_zoom)
        new_h = int(h / current_zoom)
        
        start_x = max(0, min(w - new_w, (w - new_w) // 2 + int(current_pan_x)))
        start_y = max(0, min(h - new_h, (h - new_h) // 2 + int(current_pan_y)))
        
        # Обрезаем
        end_x = min(w, start_x + new_w)
        end_y = min(h, start_y + new_h)
        cropped = frame[start_y:end_y, start_x:end_x]
        
        # Масштабируем обратно до исходного размера
        if cropped.size > 0:
            resized = cv2.resize(cropped, (w, h), interpolation=cv2.INTER_LINEAR)
            return resized
        else:
            return frame
    
    # Используем fl для применения эффекта к видео
    return clip.fl(lambda get_frame, t: make_frame(t), apply_to=['video'])


def create_camera_shake(clip, intensity=2.0, frequency=0.5):
    """
    Создает легкое движение камеры (camera shake).
    
    Args:
        clip: VideoClip
        intensity: Интенсивность движения (пиксели)
        frequency: Частота изменений (изменения в секунду)
    """
    # Генерируем плавные смещения для всего видео
    duration = clip.duration
    num_keyframes = int(duration * frequency) + 1
    
    # Генерируем ключевые точки со случайными смещениями
    np.random.seed(42)  # Для воспроизводимости
    keyframes_x = []
    keyframes_y = []
    for i in range(num_keyframes):
        keyframes_x.append(np.random.uniform(-intensity, intensity))
        keyframes_y.append(np.random.uniform(-intensity, intensity))
    
    def make_frame(t):
        # Вычисляем индекс ключевых кадров
        frame_idx = int(t * frequency)
        if frame_idx >= len(keyframes_x) - 1:
            frame_idx = len(keyframes_x) - 2
        
        # Линейная интерполяция между ключевыми кадрами
        local_progress = (t * frequency) - frame_idx
        offset_x = keyframes_x[frame_idx] * (1 - local_progress) + keyframes_x[frame_idx + 1] * local_progress
        offset_y = keyframes_y[frame_idx] * (1 - local_progress) + keyframes_y[frame_idx + 1] * local_progress
        
        frame = clip.get_frame(t)
        h, w = frame.shape[:2]
        
        # Создаем матрицу трансформации
        M = np.float32([[1, 0, offset_x], [0, 1, offset_y]])
        
        # Применяем смещение
        shifted = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        
        return shifted
    
    return clip.fl(lambda get_frame, t: make_frame(t), apply_to=['video'])


def animate_photo(
    photo_path: str,
    output_path: str = None,
    duration: float = 10.0,
    audio_path: str = None,
    ken_burns_zoom: float = 0.1,
    ken_burns_pan_x: float = 20,
    ken_burns_pan_y: float = -10,
    camera_shake_intensity: float = 2.0,
    fps: int = 30
):
    """
    Оживляет фото с эффектом Кен-Бёрнс и легким движением камеры.
    
    Args:
        photo_path: Путь к фото
        output_path: Путь для сохранения видео
        duration: Длительность видео в секундах
        audio_path: Путь к аудио файлу (опционально)
        ken_burns_zoom: Величина zoom для эффекта Кен-Бёрнс (0.1 = 10% увеличение)
        ken_burns_pan_x: Горизонтальное смещение для Кен-Бёрнс (пиксели)
        ken_burns_pan_y: Вертикальное смещение для Кен-Бёрнс (пиксели)
        camera_shake_intensity: Интенсивность движения камеры (пиксели)
        fps: Кадров в секунду
    """
    print("=" * 70)
    print("ОЖИВЛЕНИЕ ФОТО С ЭФФЕКТОМ КЕН-БЁРНС")
    print("=" * 70)
    print()
    
    # Проверяем файлы
    if not os.path.exists(photo_path):
        print(f"❌ Фото не найдено: {photo_path}")
        return None
    
    print(f"🖼️  Фото: {photo_path}")
    
    # Загружаем фото
    print("📂 Загрузка фото...")
    photo_image = cv2.imread(photo_path)
    photo_image = cv2.cvtColor(photo_image, cv2.COLOR_BGR2RGB)
    photo_height, photo_width = photo_image.shape[:2]
    
    print(f"   Размер фото: {photo_width}x{photo_height}")
    print(f"   Длительность видео: {duration} сек")
    print()
    
    # Создаем клип из фото
    print("🎬 Создание видео из фото...")
    photo_clip = ImageClip(photo_image, duration=duration)
    photo_clip = photo_clip.set_fps(fps)
    
    # Применяем эффект Кен-Бёрнс
    print("🎨 Применение эффекта Кен-Бёрнс...")
    zoom_start = 1.0
    zoom_end = 1.0 + ken_burns_zoom
    photo_clip = create_ken_burns_effect(
        photo_clip,
        zoom_start=zoom_start,
        zoom_end=zoom_end,
        pan_x=ken_burns_pan_x,
        pan_y=ken_burns_pan_y
    )
    
    print(f"   Zoom: {zoom_start:.2f} → {zoom_end:.2f}")
    print(f"   Pan: x={ken_burns_pan_x}, y={ken_burns_pan_y}")
    print()
    
    # Применяем легкое движение камеры
    if camera_shake_intensity > 0:
        print(f"📳 Применение легкого движения камеры (интенсивность: {camera_shake_intensity}px)...")
        photo_clip = create_camera_shake(photo_clip, intensity=camera_shake_intensity)
        print()
    
    # Добавляем аудио если указано
    if audio_path and os.path.exists(audio_path):
        print(f"🔊 Добавление аудио: {audio_path}")
        try:
            audio_clip = AudioFileClip(audio_path)
            # Обрезаем аудио до длительности видео
            if audio_clip.duration > duration:
                audio_clip = audio_clip.subclip(0, duration)
            elif audio_clip.duration < duration:
                # Если аудио короче, зацикливаем его
                loops_needed = int(duration / audio_clip.duration) + 1
                audio_clip = CompositeAudioClip([audio_clip] * loops_needed).subclip(0, duration)
            
            photo_clip = photo_clip.set_audio(audio_clip)
            print(f"   Аудио добавлено (длительность: {audio_clip.duration:.2f} сек)")
            print()
        except Exception as e:
            print(f"⚠️  Не удалось добавить аудио: {e}")
            print()
    
    # Округляем размеры до четных (требование H.264)
    photo_w, photo_h = photo_clip.size
    if photo_w % 2 != 0:
        photo_w = photo_w - 1
    if photo_h % 2 != 0:
        photo_h = photo_h - 1
    
    # Масштабируем до четных размеров если нужно
    if photo_w != photo_clip.size[0] or photo_h != photo_clip.size[1]:
        photo_clip = photo_clip.resize((photo_w, photo_h))
        print(f"   Размеры округлены до четных: {photo_w}x{photo_h}")
        print()
    
    # Определяем путь для сохранения
    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        photo_name = Path(photo_path).stem
        output_path = f"animated_{photo_name}_{timestamp}.mp4"
    
    print("💾 Сохранение видео...")
    print(f"   Выходной файл: {output_path}")
    print(f"   Это может занять некоторое время...")
    print()
    
    # Сохраняем видео
    try:
        photo_clip.write_videofile(
            output_path,
            codec='libx264',
            audio_codec='aac' if audio_path and os.path.exists(audio_path) else None,
            fps=fps,
            preset='medium',
            bitrate='5000k',
            threads=4,
            # Оптимизация для плееров
            write_logfile=False,
            temp_audiofile='temp-audio.m4a',
            remove_temp=True,
            # Дополнительные параметры для совместимости
            ffmpeg_params=[
                '-movflags', '+faststart',  # Перемещает метаданные в начало для быстрого старта
                '-pix_fmt', 'yuv420p',     # Стандартный формат пикселей для совместимости
                '-profile:v', 'high',      # Профиль H.264 для лучшей совместимости
                '-level', '4.0',           # Уровень H.264
            ]
        )
        
        print()
        print("=" * 70)
        print(f"✅ ВИДЕО СОХРАНЕНО: {os.path.abspath(output_path)}")
        print("=" * 70)
        
        return output_path
        
    except Exception as e:
        print(f"\n❌ Ошибка при сохранении: {e}")
        import traceback
        traceback.print_exc()
        return None
    
    finally:
        # Освобождаем ресурсы
        photo_clip.close()
        if audio_path and os.path.exists(audio_path) and 'audio_clip' in locals():
            audio_clip.close()


def main():
    parser = argparse.ArgumentParser(
        description='Оживление фото с эффектом Кен-Бёрнс и легким движением камеры',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры:
  python animate_photo_ken_burns.py driver.jpg
  python animate_photo_ken_burns.py driver.jpg output.mp4 --duration 15
  python animate_photo_ken_burns.py driver.jpg output.mp4 --audio audio.mp3
  python animate_photo_ken_burns.py driver.jpg --zoom 0.15 --pan-x 30 --pan-y -15
        """
    )
    
    parser.add_argument('photo', help='Путь к фото')
    parser.add_argument('output', nargs='?', help='Путь для сохранения видео (опционально)')
    parser.add_argument('--duration', '-d', type=float, default=10.0,
                       help='Длительность видео в секундах (по умолчанию: 10)')
    parser.add_argument('--audio', '-a', type=str, default=None,
                       help='Путь к аудио файлу (опционально)')
    parser.add_argument('--zoom', type=float, default=0.1,
                       help='Величина zoom для эффекта Кен-Бёрнс (по умолчанию: 0.1 = 10%%)')
    parser.add_argument('--pan-x', type=float, default=20,
                       help='Горизонтальное смещение для Кен-Бёрнс в пикселях (по умолчанию: 20)')
    parser.add_argument('--pan-y', type=float, default=-10,
                       help='Вертикальное смещение для Кен-Бёрнс в пикселях (по умолчанию: -10)')
    parser.add_argument('--shake', type=float, default=2.0,
                       help='Интенсивность движения камеры в пикселях (по умолчанию: 2.0)')
    parser.add_argument('--fps', type=int, default=30,
                       help='Кадров в секунду (по умолчанию: 30)')
    
    args = parser.parse_args()
    
    result = animate_photo(
        photo_path=args.photo,
        output_path=args.output,
        duration=args.duration,
        audio_path=args.audio,
        ken_burns_zoom=args.zoom,
        ken_burns_pan_x=args.pan_x,
        ken_burns_pan_y=args.pan_y,
        camera_shake_intensity=args.shake,
        fps=args.fps
    )
    
    if not result:
        sys.exit(1)


if __name__ == "__main__":
    main()

