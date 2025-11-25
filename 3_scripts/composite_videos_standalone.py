"""
Автономный скрипт для композитинга видео аватара на анимированный фон.

Использование:
    python composite_videos_standalone.py <путь_к_папке> [output.mp4]
    
Примеры:
    python composite_videos_standalone.py workflow/temp/20251123_200445
    python composite_videos_standalone.py workflow/temp/20251123_200445 final_video.mp4
"""

import sys
import os
import numpy as np
from pathlib import Path
from datetime import datetime

try:
    from moviepy.editor import VideoFileClip
    MOVIEPY_AVAILABLE = True
except ImportError:
    MOVIEPY_AVAILABLE = False
    print("❌ moviepy не установлен. Установите: pip install moviepy==1.0.3")
    sys.exit(1)

try:
    import cv2
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False
    print("❌ opencv-python не установлен. Установите: pip install opencv-python")
    sys.exit(1)

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    print("⚠️  mediapipe не установлен. Будет использован упрощенный метод удаления фона")


def detect_face_opencv(image):
    """
    Детектирует лицо на изображении используя OpenCV.
    
    Returns:
        (x, y, width, height) или None если лицо не найдено
    """
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY) if len(image.shape) == 3 else image
    
    face_cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    face_cascade = cv2.CascadeClassifier(face_cascade_path)
    
    if face_cascade.empty():
        return None
    
    faces = face_cascade.detectMultiScale(gray, 1.1, 4)
    
    if len(faces) > 0:
        # Берем самое большое лицо
        faces = sorted(faces, key=lambda x: x[2] * x[3], reverse=True)
        x, y, w, h = faces[0]
        return (x, y, w, h)
    
    return None


def create_face_mask_segmentation(frame, face_bbox, expand_factor=2.5, feather_size=50):
    """
    Создает маску для области лица с мягкими краями.
    
    Args:
        frame: Кадр видео
        face_bbox: (x, y, width, height) области лица
        expand_factor: Коэффициент расширения области (для захвата головы + прически)
        feather_size: Размер размытия краев маски
    
    Returns:
        Маска (0-255) с мягкими краями
    """
    h, w = frame.shape[:2]
    mask = np.zeros((h, w), dtype=np.uint8)
    
    fx, fy, fw, fh = face_bbox
    
    # Расширяем область лица (для захвата всей головы + прически + шеи)
    # Увеличенный коэффициент для захвата прически
    center_x = fx + fw // 2
    center_y = fy + fh // 2
    
    # Вертикальное расширение больше (для прически сверху)
    expand_h = expand_factor * 1.3  # Еще больше вертикальное расширение
    expand_w = expand_factor
    
    new_w = int(fw * expand_w)
    new_h = int(fh * expand_h)
    
    # Создаем эллиптическую маску
    axes = (new_w // 2, new_h // 2)
    cv2.ellipse(mask, (center_x, center_y), axes, 0, 0, 360, 255, -1)
    
    # Применяем размытие для мягких краев (feather)
    # Увеличенный размер для более плавного перехода
    blur_kernel = feather_size * 2 + 1
    mask = cv2.GaussianBlur(mask, (blur_kernel, blur_kernel), 0)
    
    return mask


def remove_background_mediapipe(frame):
    """
    Удаляет фон используя MediaPipe Selfie Segmentation.
    
    Args:
        frame: Кадр видео (RGB)
    
    Returns:
        Маска (0-255), где 255 - человек, 0 - фон
    """
    if not MEDIAPIPE_AVAILABLE:
        return None
    
    mp_selfie_segmentation = mp.solutions.selfie_segmentation
    with mp_selfie_segmentation.SelfieSegmentation(model_selection=1) as selfie_segmentation:
        results = selfie_segmentation.process(frame)
        
        # Конвертируем маску в uint8
        mask = (results.segmentation_mask * 255).astype(np.uint8)
        
        return mask


def remove_background_simple(frame, face_bbox, expand_factor=2.5, feather_size=50):
    """
    Упрощенное удаление фона на основе области лица.
    Используется если MediaPipe недоступен.
    
    Args:
        frame: Кадр видео
        face_bbox: (x, y, width, height) области лица
        expand_factor: Коэффициент расширения области
        feather_size: Размер размытия краев маски
    
    Returns:
        Маска (0-255)
    """
    return create_face_mask_segmentation(frame, face_bbox, expand_factor, feather_size)


def composite_videos(
    avatar_video_path: str,
    background_video_path: str,
    output_path: str = None,
    feather_size: int = 50,
    expand_factor: float = 2.5,
    ken_burns_zoom: float = 0.1,
    ken_burns_pan_x: float = 20,
    ken_burns_pan_y: float = -10
):
    """
    Накладывает видео с аватаром на анимированное фото.
    
    Args:
        avatar_video_path: Путь к видео с аватаром
        background_video_path: Путь к анимированному фото
        output_path: Путь для сохранения результата
        feather_size: Размер размытия краев маски (по умолчанию 50 для плавных переходов)
        expand_factor: Коэффициент расширения области лица (по умолчанию 2.5 для захвата головы + прически)
        ken_burns_zoom: Параметр зума Кен-Бёрнс (для динамической коррекции позиции)
        ken_burns_pan_x: Горизонтальное смещение Кен-Бёрнс (для динамической коррекции позиции)
        ken_burns_pan_y: Вертикальное смещение Кен-Бёрнс (для динамической коррекции позиции)
    """
    print("=" * 70)
    print("КОМПОЗИТИНГ ВИДЕО: АВАТАР НА АНИМИРОВАННЫЙ ФОН")
    print("=" * 70)
    print()
    
    # Проверяем файлы
    if not os.path.exists(avatar_video_path):
        print(f"❌ Видео с аватаром не найдено: {avatar_video_path}")
        return None
    
    if not os.path.exists(background_video_path):
        print(f"❌ Анимированное фото не найдено: {background_video_path}")
        return None
    
    print(f"👤 Видео с аватаром: {avatar_video_path}")
    print(f"🖼️  Анимированный фон: {background_video_path}")
    print()
    
    # Загружаем видео
    print("📂 Загрузка видео...")
    avatar_clip = VideoFileClip(avatar_video_path)
    background_clip = VideoFileClip(background_video_path)
    
    avatar_duration = avatar_clip.duration
    background_duration = background_clip.duration
    video_duration = min(avatar_duration, background_duration)
    
    avatar_size = avatar_clip.size  # (width, height)
    background_size = background_clip.size
    
    print(f"   Аватар: {avatar_size[0]}x{avatar_size[1]}, длительность: {avatar_duration:.2f} сек")
    print(f"   Фон: {background_size[0]}x{background_size[1]}, длительность: {background_duration:.2f} сек")
    print(f"   Итоговая длительность: {video_duration:.2f} сек")
    print()
    
    # Обрезаем видео до одинаковой длительности
    if avatar_duration > video_duration:
        avatar_clip = avatar_clip.subclip(0, video_duration)
    if background_duration > video_duration:
        background_clip = background_clip.subclip(0, video_duration)
    
    # Детектируем лица в первом кадре
    print("🔍 Детекция лиц...")
    avatar_first_frame = avatar_clip.get_frame(0)
    background_first_frame = background_clip.get_frame(0)
    
    face_avatar = detect_face_opencv(avatar_first_frame)
    face_background = detect_face_opencv(background_first_frame)
    
    if not face_avatar:
        print("❌ Лицо в видео с аватаром не найдено!")
        return None
    
    if not face_background:
        print("❌ Лицо на анимированном фото не найдено!")
        return None
    
    ax, ay, aw, ah = face_avatar
    bx, by, bw, bh = face_background
    
    print(f"✅ Лицо в аватаре: x={ax}, y={ay}, размер={aw}x{ah}")
    print(f"✅ Лицо на фоне: x={bx}, y={by}, размер={bw}x{bh}")
    print()
    
    # Вычисляем параметры для выравнивания
    print("⚙️  Вычисление параметров композитинга...")
    
    # Масштаб для совпадения размеров лиц
    scale_factor = bw / aw if aw > 0 else 1.0
    
    # Центры лиц
    avatar_face_center_x = ax + aw // 2
    avatar_face_center_y = ay + ah // 2
    background_face_center_x = bx + bw // 2
    background_face_center_y = by + bh // 2
    
    # Смещение для выравнивания центров лиц
    offset_x = background_face_center_x - avatar_face_center_x * scale_factor
    offset_y = background_face_center_y - avatar_face_center_y * scale_factor
    
    print(f"   Масштаб: {scale_factor:.2f}x")
    print(f"   Смещение: x={offset_x:.0f}, y={offset_y:.0f}")
    print(f"   Параметры маски: expand_factor={expand_factor}, feather_size={feather_size}")
    print()
    
    # Создаем функцию для обработки каждого кадра
    print("🎨 Создание композиции...")
    
    # Используем MediaPipe для удаления фона если доступен
    use_mediapipe = MEDIAPIPE_AVAILABLE
    
    if use_mediapipe:
        print("   Используется MediaPipe для удаления фона")
    else:
        print("   Используется упрощенный метод удаления фона")
    
    def process_frame(t):
        # Получаем кадры
        avatar_frame = avatar_clip.get_frame(t)
        background_frame = background_clip.get_frame(t)
        
        h, w = background_frame.shape[:2]
        
        # Удаляем фон с аватара
        if use_mediapipe:
            # Используем MediaPipe для сегментации
            segmentation_mask = remove_background_mediapipe(avatar_frame)
            
            # Создаем маску только для области лица с увеличенным расширением
            face_mask = create_face_mask_segmentation(avatar_frame, face_avatar, expand_factor, feather_size)
            
            # Комбинируем маски (сегментация + область лица)
            combined_mask = cv2.bitwise_and(segmentation_mask, face_mask)
        else:
            # Упрощенный метод - только маска области лица с увеличенным расширением
            combined_mask = remove_background_simple(avatar_frame, face_avatar, expand_factor, feather_size)
        
        # Масштабируем аватар
        if scale_factor != 1.0:
            new_w = int(avatar_size[0] * scale_factor)
            new_h = int(avatar_size[1] * scale_factor)
            avatar_frame = cv2.resize(avatar_frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
            combined_mask = cv2.resize(combined_mask, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        
        # Нормализуем маску для alpha blending
        mask_normalized = combined_mask.astype(np.float32) / 255.0
        
        # Применяем более плавную кривую для маски (gamma correction для мягких краев)
        # Это создает более естественный переход
        mask_normalized = np.power(mask_normalized, 0.6)  # Еще более плавный переход
        
        mask_3d = np.stack([mask_normalized] * 3, axis=-1)
        
        # Вычисляем позицию для наложения с учетом Кен-Бёрнс
        # При zoom/pan фона позиция лица на фоне смещается, нужно корректировать позицию аватара
        progress = t / video_duration if video_duration > 0 else 0
        
        # Вычисляем текущее смещение из-за Кен-Бёрнс
        # При zoom центр изображения смещается к центру кадра
        # При pan происходит линейное смещение
        # Упрощенная модель: учитываем pan и частично zoom
        ken_burns_offset_x = ken_burns_pan_x * progress
        ken_burns_offset_y = ken_burns_pan_y * progress
        
        # Корректируем позицию аватара с учетом смещения фона
        pos_x = int(offset_x - ken_burns_offset_x)
        pos_y = int(offset_y - ken_burns_offset_y)
        
        # Ограничиваем границами
        avatar_h, avatar_w = avatar_frame.shape[:2]
        end_x = min(w, pos_x + avatar_w)
        end_y = min(h, pos_y + avatar_h)
        start_x = max(0, pos_x)
        start_y = max(0, pos_y)
        
        # Обрезаем если нужно
        if pos_x < 0:
            avatar_frame = avatar_frame[:, -pos_x:]
            mask_3d = mask_3d[:, -pos_x:]
            pos_x = 0
        if pos_y < 0:
            avatar_frame = avatar_frame[-pos_y:, :]
            mask_3d = mask_3d[-pos_y:, :]
            pos_y = 0
        
        avatar_crop_h, avatar_crop_w = avatar_frame.shape[:2]
        if end_x - start_x < avatar_crop_w:
            avatar_frame = avatar_frame[:, :end_x - start_x]
            mask_3d = mask_3d[:, :end_x - start_x]
        if end_y - start_y < avatar_crop_h:
            avatar_frame = avatar_frame[:end_y - start_y, :]
            mask_3d = mask_3d[:end_y - start_y, :]
        
        # Создаем результат
        result = background_frame.copy()
        
        # Накладываем аватар с улучшенным alpha blending
        bg_region = result[start_y:start_y+avatar_frame.shape[0], start_x:start_x+avatar_frame.shape[1]]
        
        if bg_region.shape == avatar_frame.shape:
            # Улучшенный blending с более плавным переходом
            # Используем более мягкую формулу для лучшего смешивания
            blended = bg_region.astype(np.float32) * (1 - mask_3d) + avatar_frame.astype(np.float32) * mask_3d
            # Применяем небольшое сглаживание для уменьшения видимости границ
            blended = np.clip(blended, 0, 255).astype(np.uint8)
            result[start_y:start_y+avatar_frame.shape[0], start_x:start_x+avatar_frame.shape[1]] = blended
        
        return result
    
    # Создаем новый клип с обработанными кадрами
    final_clip = background_clip.fl(lambda get_frame, t: process_frame(t), apply_to=['video'])
    
    # Округляем размеры до четных (требование H.264)
    final_w, final_h = background_size
    if final_w % 2 != 0:
        final_w = final_w - 1
    if final_h % 2 != 0:
        final_h = final_h - 1
    
    # Масштабируем до четных размеров если нужно
    if final_w != background_size[0] or final_h != background_size[1]:
        final_clip = final_clip.resize((final_w, final_h))
        print(f"   Размеры округлены до четных: {final_w}x{final_h}")
    
    # Добавляем аудио из фонового видео (или аватара, если у фона нет аудио)
    if background_clip.audio is not None:
        final_clip = final_clip.set_audio(background_clip.audio)
    elif avatar_clip.audio is not None:
        # Обрезаем аудио до нужной длительности
        audio = avatar_clip.audio.subclip(0, video_duration)
        final_clip = final_clip.set_audio(audio)
    
    # Определяем путь для сохранения
    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = f"composite_final_{timestamp}.mp4"
    
    print()
    print("💾 Сохранение видео...")
    print(f"   Выходной файл: {output_path}")
    print(f"   Это может занять некоторое время...")
    print()
    
    # Сохраняем видео
    try:
        final_clip.write_videofile(
            output_path,
            codec='libx264',
            audio_codec='aac',
            fps=background_clip.fps,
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
        avatar_clip.close()
        background_clip.close()
        if 'final_clip' in locals():
            final_clip.close()


def main():
    if len(sys.argv) < 2:
        print("❌ Ошибка: Укажите путь к папке с видеофайлами")
        print("\nИспользование:")
        print("  python composite_videos_standalone.py <путь_к_папке> [output.mp4]")
        print("\nПримеры:")
        print("  python composite_videos_standalone.py workflow/temp/20251123_200445")
        print("  python composite_videos_standalone.py workflow/temp/20251123_200445 final_video.mp4")
        sys.exit(1)
    
    folder_path = Path(sys.argv[1])
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not folder_path.exists():
        print(f"❌ Папка не найдена: {folder_path}")
        sys.exit(1)
    
    # Ищем файлы в папке
    avatar_video = folder_path / "avatar_video.mp4"
    background_video = folder_path / "animated_background.mp4"
    
    if not avatar_video.exists():
        print(f"❌ Файл avatar_video.mp4 не найден в папке: {folder_path}")
        sys.exit(1)
    
    if not background_video.exists():
        print(f"❌ Файл animated_background.mp4 не найден в папке: {folder_path}")
        sys.exit(1)
    
    print(f"📁 Папка: {folder_path}")
    print(f"👤 Аватар: {avatar_video}")
    print(f"🖼️  Фон: {background_video}")
    print()
    
    # Запускаем композитинг с улучшенными параметрами
    result = composite_videos(
        avatar_video_path=str(avatar_video),
        background_video_path=str(background_video),
        output_path=output_path,
        feather_size=50,      # Увеличенный размер для плавных переходов
        expand_factor=2.5,    # Для захвата головы + прически
        ken_burns_zoom=0.1,   # Параметры Кен-Бёрнс (можно настроить)
        ken_burns_pan_x=20,
        ken_burns_pan_y=-10
    )
    
    if not result:
        sys.exit(1)


if __name__ == "__main__":
    main()


