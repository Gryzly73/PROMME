"""
Композитинг видео с аватаром на фон исходного фото
с эффектом Кен-Бёрнс и легким движением камеры.

Использование:
    python composite_video_with_background.py <video_with_avatar.mp4> <background_photo.jpg> [output.mp4]

Примеры:
    python composite_video_with_background.py video_20251123_045114.mp4 driver.jpg
    python composite_video_with_background.py video.mp4 photo.jpg final_video.mp4
"""

import sys
import os
import numpy as np
from pathlib import Path
from datetime import datetime

# Проверка зависимостей
try:
    from moviepy.editor import VideoFileClip, ImageClip, CompositeVideoClip
    MOVIEPY_AVAILABLE = True
except ImportError:
    MOVIEPY_AVAILABLE = False
    print("⚠️  moviepy не установлен. Установите: pip install moviepy")

try:
    import cv2
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False
    print("⚠️  opencv-python не установлен. Установите: pip install opencv-python")

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    # MediaPipe опционален - используем OpenCV как альтернативу


def detect_face_opencv(image):
    """
    Детектирует лицо на изображении используя OpenCV.
    
    Returns:
        (x, y, width, height) или None если лицо не найдено
    """
    if not OPENCV_AVAILABLE:
        return None
    
    # Конвертируем в grayscale для детектора
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY) if len(image.shape) == 3 else image
    
    # Загружаем каскад для детекции лица
    face_cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    face_cascade = cv2.CascadeClassifier(face_cascade_path)
    
    if face_cascade.empty():
        return None
    
    faces = face_cascade.detectMultiScale(gray, 1.1, 4)
    
    if len(faces) > 0:
        # Берем первое найденное лицо (самое большое)
        x, y, w, h = faces[0]
        return (x, y, w, h)
    
    return None


def detect_face_mediapipe(image):
    """
    Детектирует лицо на изображении используя MediaPipe.
    
    Returns:
        (x, y, width, height) или None если лицо не найдено
    """
    if not MEDIAPIPE_AVAILABLE:
        return None
    
    mp_face_detection = mp.solutions.face_detection
    mp_drawing = mp.solutions.drawing_utils
    
    with mp_face_detection.FaceDetection(model_selection=0, min_detection_confidence=0.5) as face_detection:
        # MediaPipe ожидает RGB
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB) if len(image.shape) == 3 else image
        results = face_detection.process(rgb_image)
        
        if results.detections:
            detection = results.detections[0]
            bbox = detection.location_data.relative_bounding_box
            
            h, w = image.shape[:2]
            x = int(bbox.xmin * w)
            y = int(bbox.ymin * h)
            width = int(bbox.width * w)
            height = int(bbox.height * h)
            
            return (x, y, width, height)
    
    return None


def detect_face(image, method='auto'):
    """
    Детектирует лицо на изображении.
    
    Args:
        image: numpy array изображения
        method: 'mediapipe', 'opencv', или 'auto'
    
    Returns:
        (x, y, width, height) или None
    """
    if method == 'auto':
        # Пробуем MediaPipe сначала (точнее), затем OpenCV
        if MEDIAPIPE_AVAILABLE:
            result = detect_face_mediapipe(image)
            if result:
                return result
        
        if OPENCV_AVAILABLE:
            return detect_face_opencv(image)
        
        return None
    elif method == 'mediapipe':
        return detect_face_mediapipe(image)
    elif method == 'opencv':
        return detect_face_opencv(image)
    
    return None


def create_ken_burns_effect(clip, zoom_start=1.0, zoom_end=1.1, pan_x=0, pan_y=0):
    """
    Создает эффект Кен-Бёрнс (zoom + pan) для клипа.
    
    Args:
        clip: VideoClip или ImageClip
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


def composite_video_with_background(
    video_path: str,
    background_photo_path: str,
    output_path: str = None,
    face_detection_method: str = 'auto',
    ken_burns_zoom: float = 0.1,
    ken_burns_pan_x: float = 0,
    ken_burns_pan_y: float = 0,
    camera_shake_intensity: float = 2.0,
    face_region_scale: float = 2.5
):
    """
    Композитирует видео с аватаром на фон фото с эффектами.
    
    Args:
        video_path: Путь к видео с аватаром
        background_photo_path: Путь к фото-фону
        output_path: Путь для сохранения результата
        face_detection_method: Метод детекции лица ('auto', 'mediapipe', 'opencv')
        ken_burns_zoom: Величина zoom для эффекта Кен-Бёрнс (0.1 = 10% увеличение)
        ken_burns_pan_x: Горизонтальное смещение для Кен-Бёрнс (пиксели)
        ken_burns_pan_y: Вертикальное смещение для Кен-Бёрнс (пиксели)
        camera_shake_intensity: Интенсивность движения камеры (пиксели)
        face_region_scale: Масштаб области вокруг лица (2.5 = захватывает голову и плечи)
    """
    if not MOVIEPY_AVAILABLE:
        print("❌ moviepy не установлен. Установите: pip install moviepy")
        return None
    
    print("=" * 70)
    print("КОМПОЗИТИНГ ВИДЕО С ФОНОМ")
    print("=" * 70)
    print()
    
    # Проверяем файлы
    if not os.path.exists(video_path):
        print(f"❌ Видео не найдено: {video_path}")
        return None
    
    if not os.path.exists(background_photo_path):
        print(f"❌ Фото не найдено: {background_photo_path}")
        return None
    
    print(f"📹 Видео: {video_path}")
    print(f"🖼️  Фото: {background_photo_path}")
    print()
    
    # Загружаем видео и фото
    print("📂 Загрузка файлов...")
    video_clip = VideoFileClip(video_path)
    background_image = cv2.imread(background_photo_path)
    background_image = cv2.cvtColor(background_image, cv2.COLOR_BGR2RGB)
    
    video_duration = video_clip.duration
    video_size = video_clip.size  # (width, height)
    photo_size = (background_image.shape[1], background_image.shape[0])  # (width, height)
    
    print(f"   Видео: {video_size[0]}x{video_size[1]}, длительность: {video_duration:.2f} сек")
    print(f"   Фото: {photo_size[0]}x{photo_size[1]}")
    print()
    
    # Детектируем лицо на фото
    print("🔍 Детекция лица на фото...")
    face_photo = detect_face(background_image, method=face_detection_method)
    
    if not face_photo:
        print("⚠️  Лицо на фото не найдено. Используем центр фото.")
        face_photo = (photo_size[0] // 2, photo_size[1] // 2, 200, 200)
    else:
        fx, fy, fw, fh = face_photo
        print(f"✅ Лицо найдено на фото: x={fx}, y={fy}, размер={fw}x{fh}")
    
    # Детектируем лицо в первом кадре видео
    print("🔍 Детекция лица в видео...")
    first_frame = video_clip.get_frame(0)
    face_video = detect_face(first_frame, method=face_detection_method)
    
    if not face_video:
        print("⚠️  Лицо в видео не найдено. Используем центр видео.")
        face_video = (video_size[0] // 2, video_size[1] // 2, 200, 200)
    else:
        vx, vy, vw, vh = face_video
        print(f"✅ Лицо найдено в видео: x={vx}, y={vy}, размер={vw}x{vh}")
    
    print()
    
    # Вычисляем параметры для выравнивания
    fx, fy, fw, fh = face_photo
    vx, vy, vw, vh = face_video
    
    # Масштабируем область лица для захвата головы и плеч
    face_region_w = int(fw * face_region_scale)
    face_region_h = int(fh * face_region_scale)
    
    # Вычисляем смещение для выравнивания лиц
    offset_x = fx - vx
    offset_y = fy - vy
    
    # Масштабируем видео если нужно (чтобы размеры лиц совпадали)
    scale_factor = fw / vw if vw > 0 else 1.0
    target_video_w = int(video_size[0] * scale_factor)
    target_video_h = int(video_size[1] * scale_factor)
    
    print(f"⚙️  Параметры композитинга:")
    print(f"   Масштаб видео: {scale_factor:.2f}x")
    print(f"   Смещение: x={offset_x}, y={offset_y}")
    print()
    
    # Создаем фон из фото с эффектом Кен-Бёрнс
    print("🎬 Применение эффекта Кен-Бёрнс к фону...")
    background_clip = ImageClip(background_image, duration=video_duration)
    
    # Применяем Кен-Бёрнс эффект
    zoom_start = 1.0
    zoom_end = 1.0 + ken_burns_zoom
    background_clip = create_ken_burns_effect(
        background_clip,
        zoom_start=zoom_start,
        zoom_end=zoom_end,
        pan_x=ken_burns_pan_x,
        pan_y=ken_burns_pan_y
    )
    
    # Масштабируем фон до размера видео (если нужно)
    if photo_size != video_size:
        background_clip = background_clip.resize(video_size)
    
    print(f"   Zoom: {zoom_start:.2f} → {zoom_end:.2f}")
    print(f"   Pan: x={ken_burns_pan_x}, y={ken_burns_pan_y}")
    print()
    
    # Обрабатываем видео: вырезаем область лица и позиционируем
    print("🎥 Обработка видео с аватаром...")
    
    # Вычисляем область для вырезания из видео (голова + плечи)
    face_region_x = max(0, vx - int(vw * (face_region_scale - 1) / 2))
    face_region_y = max(0, vy - int(vh * (face_region_scale - 1) / 2))
    face_region_w = int(vw * face_region_scale)
    face_region_h = int(vh * face_region_scale)
    
    # Ограничиваем размерами видео
    face_region_w = min(face_region_w, video_size[0] - face_region_x)
    face_region_h = min(face_region_h, video_size[1] - face_region_y)
    
    print(f"   Область вырезания из видео: ({face_region_x}, {face_region_y}) размер {face_region_w}x{face_region_h}")
    
    # Вырезаем область лица из видео
    def extract_face_region(get_frame, t):
        frame = get_frame(t)
        h, w = frame.shape[:2]
        
        # Вырезаем область
        end_x = min(w, face_region_x + face_region_w)
        end_y = min(h, face_region_y + face_region_h)
        cropped = frame[face_region_y:end_y, face_region_x:end_x]
        
        return cropped
    
    # Создаем клип с вырезанной областью лица
    face_clip = video_clip.fl(lambda get_frame, t: extract_face_region(get_frame, t), apply_to=['video'])
    face_clip = face_clip.set_duration(video_duration)
    
    # Масштабируем вырезанную область до размера на фото
    target_face_w = int(fw * face_region_scale)
    target_face_h = int(fh * face_region_scale)
    
    if face_region_w > 0 and face_region_h > 0:
        scale_to_photo = min(target_face_w / face_region_w, target_face_h / face_region_h)
        if scale_to_photo != 1.0:
            new_w = int(face_region_w * scale_to_photo)
            new_h = int(face_region_h * scale_to_photo)
            face_clip = face_clip.resize((new_w, new_h))
    
    # Вычисляем позицию на фоне (чтобы лица совпадали)
    # Центр лица на фото
    face_center_x = fx + fw // 2
    face_center_y = fy + fh // 2
    
    # Позиция для размещения вырезанной области
    position_x = face_center_x - target_face_w // 2
    position_y = face_center_y - target_face_h // 2
    
    # Ограничиваем границами
    position_x = max(0, min(video_size[0] - target_face_w, position_x))
    position_y = max(0, min(video_size[1] - target_face_h, position_y))
    
    print(f"   Позиция на фоне: ({position_x}, {position_y})")
    print()
    
    # Применяем легкое движение камеры к вырезанной области
    if camera_shake_intensity > 0:
        print(f"📳 Применение легкого движения камеры (интенсивность: {camera_shake_intensity}px)...")
        face_clip = create_camera_shake(face_clip, intensity=camera_shake_intensity)
    
    # Создаем композицию
    print("🎨 Создание финальной композиции...")
    
    # Позиционируем вырезанную область на фоне
    face_positioned = face_clip.set_position((position_x, position_y))
    
    # Создаем финальный клип
    final_clip = CompositeVideoClip([background_clip, face_positioned], size=video_size)
    
    # Добавляем аудио из исходного видео (если есть)
    if video_clip.audio is not None:
        print("🔊 Добавление аудио из исходного видео...")
        final_clip = final_clip.set_audio(video_clip.audio)
    
    # Определяем путь для сохранения
    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = f"composite_video_{timestamp}.mp4"
    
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
            audio_codec='aac' if video_clip.audio else None,
            fps=video_clip.fps,
            preset='medium',
            bitrate='5000k',
            threads=4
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
        video_clip.close()
        background_clip.close()
        if 'final_clip' in locals():
            final_clip.close()


def main():
    if len(sys.argv) < 3:
        print("❌ Ошибка: Укажите путь к видео и фото")
        print("\nИспользование:")
        print("  python composite_video_with_background.py <video.mp4> <photo.jpg> [output.mp4]")
        print("\nПримеры:")
        print("  python composite_video_with_background.py video_20251123_045114.mp4 driver.jpg")
        print("  python composite_video_with_background.py video.mp4 photo.jpg final.mp4")
        print("\nПараметры:")
        print("  video.mp4  - видео с аватаром")
        print("  photo.jpg  - фото-фон")
        print("  output.mp4 - (опционально) имя выходного файла")
        sys.exit(1)
    
    video_path = sys.argv[1]
    photo_path = sys.argv[2]
    output_path = sys.argv[3] if len(sys.argv) > 3 else None
    
    result = composite_video_with_background(
        video_path=video_path,
        background_photo_path=photo_path,
        output_path=output_path,
        ken_burns_zoom=0.1,  # 10% увеличение
        ken_burns_pan_x=20,  # Легкое горизонтальное движение
        ken_burns_pan_y=-10,  # Легкое вертикальное движение
        camera_shake_intensity=2.0,  # Легкое дрожание камеры
        face_region_scale=2.5  # Захватываем голову и плечи
    )
    
    if not result:
        sys.exit(1)


if __name__ == "__main__":
    main()

