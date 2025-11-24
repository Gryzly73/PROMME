"""
Автономный скрипт для бесшовного композитинга видео аватара на анимированное фото
с эффектами Кен-Бёрнс и движения камеры.

Использование:
    python composite_video_with_animated_photo.py <путь_к_папке> [output.mp4] [--ken-burns-zoom ZOOM] [--ken-burns-pan-x X] [--ken-burns-pan-y Y] [--camera-shake INTENSITY]
    
Примеры:
    python composite_video_with_animated_photo.py workflow/temp/20251123_200445
    python composite_video_with_animated_photo.py workflow/temp/20251123_200445 final_video.mp4 --ken-burns-zoom 0.15 --camera-shake 3.0
"""

import sys
import os
import numpy as np
import argparse
from pathlib import Path
from datetime import datetime

try:
    from moviepy.editor import VideoFileClip, ImageClip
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
    print("⚠️  mediapipe не установлен. Будет использован упрощенный метод")
    print("   Рекомендуется установить: pip install mediapipe")


def detect_face_opencv(image):
    """Детектирует лицо на изображении используя OpenCV."""
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY) if len(image.shape) == 3 else image
    face_cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    face_cascade = cv2.CascadeClassifier(face_cascade_path)
    
    if face_cascade.empty():
        return None
    
    faces = face_cascade.detectMultiScale(gray, 1.1, 4)
    if len(faces) > 0:
        faces = sorted(faces, key=lambda x: x[2] * x[3], reverse=True)
        x, y, w, h = faces[0]
        return (x, y, w, h)
    return None


def get_face_landmarks_mediapipe(image):
    """
    Получает ключевые точки лица используя MediaPipe Face Mesh.
    Возвращает словарь с ключевыми точками или None.
    """
    if not MEDIAPIPE_AVAILABLE:
        return None
    
    mp_face_mesh = mp.solutions.face_mesh
    h, w = image.shape[:2]
    
    with mp_face_mesh.FaceMesh(
        static_image_mode=True,
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5
    ) as face_mesh:
        results = face_mesh.process(image)
        
        if results.multi_face_landmarks:
            landmarks = results.multi_face_landmarks[0]
            
            # Извлекаем ключевые точки
            points = {}
            for idx, landmark in enumerate(landmarks.landmark):
                x = int(landmark.x * w)
                y = int(landmark.y * h)
                points[idx] = (x, y)
            
            # Важные точки для выравнивания
            nose_tip = points.get(4, None)
            chin = points.get(152, None)
            left_eye = points.get(33, None)
            right_eye = points.get(263, None)
            mouth_left = points.get(61, None)
            mouth_right = points.get(291, None)
            
            return {
                'nose_tip': nose_tip,
                'chin': chin,
                'left_eye': left_eye,
                'right_eye': right_eye,
                'mouth_left': mouth_left,
                'mouth_right': mouth_right,
                'all_points': points
            }
    
    return None


def create_precise_face_mask(frame, landmarks=None, face_bbox=None, expand_factor=2.3):
    """Создает точную маску лица на основе MediaPipe landmarks или bbox."""
    h, w = frame.shape[:2]
    mask = np.zeros((h, w), dtype=np.uint8)
    
    if landmarks and landmarks.get('all_points'):
        points = landmarks['all_points']
        face_contour_indices = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26]
        
        contour_points = []
        for idx in face_contour_indices:
            if idx in points:
                contour_points.append(points[idx])
        
        for idx in [10, 151, 9, 10]:
            if idx in points:
                contour_points.append(points[idx])
        
        if len(contour_points) > 3:
            pts = np.array(contour_points, dtype=np.int32)
            cv2.fillPoly(mask, [pts], 255)
            kernel = np.ones((int(h * 0.05), int(w * 0.05)), np.uint8)
            mask = cv2.dilate(mask, kernel, iterations=2)
        else:
            if face_bbox:
                fx, fy, fw, fh = face_bbox
                center_x = fx + fw // 2
                center_y = fy + fh // 2
                axes = (int(fw * expand_factor // 2), int(fh * expand_factor * 1.3 // 2))
                cv2.ellipse(mask, (center_x, center_y), axes, 0, 0, 360, 255, -1)
    elif face_bbox:
        fx, fy, fw, fh = face_bbox
        center_x = fx + fw // 2
        center_y = fy + fh // 2
        expand_h = expand_factor * 1.3
        expand_w = expand_factor
        axes = (int(fw * expand_w // 2), int(fh * expand_h // 2))
        cv2.ellipse(mask, (center_x, center_y), axes, 0, 0, 360, 255, -1)
    else:
        return mask
    
    return mask


def remove_background_mediapipe_precise(frame):
    """Точное удаление фона используя MediaPipe Selfie Segmentation."""
    if not MEDIAPIPE_AVAILABLE:
        return None
    
    mp_selfie_segmentation = mp.solutions.selfie_segmentation
    with mp_selfie_segmentation.SelfieSegmentation(model_selection=1) as selfie_segmentation:
        results = selfie_segmentation.process(frame)
        mask = (results.segmentation_mask * 255).astype(np.uint8)
        
        mask = cv2.medianBlur(mask, 5)
        kernel = np.ones((3, 3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        return mask


def align_faces_by_landmarks(avatar_landmarks, photo_landmarks):
    """Вычисляет параметры трансформации для выравнивания лиц по ключевым точкам."""
    if not avatar_landmarks or not photo_landmarks:
        return None, 0, 0, 0
    
    avatar_nose = avatar_landmarks.get('nose_tip')
    photo_nose = photo_landmarks.get('nose_tip')
    
    avatar_eye_left = avatar_landmarks.get('left_eye')
    avatar_eye_right = avatar_landmarks.get('right_eye')
    photo_eye_left = photo_landmarks.get('left_eye')
    photo_eye_right = photo_landmarks.get('right_eye')
    
    if not avatar_nose or not photo_nose:
        return None, 0, 0, 0
    
    if avatar_eye_left and avatar_eye_right and photo_eye_left and photo_eye_right:
        avatar_eye_dist = np.sqrt(
            (avatar_eye_right[0] - avatar_eye_left[0])**2 + 
            (avatar_eye_right[1] - avatar_eye_left[1])**2
        )
        photo_eye_dist = np.sqrt(
            (photo_eye_right[0] - photo_eye_left[0])**2 + 
            (photo_eye_right[1] - photo_eye_left[1])**2
        )
        
        if avatar_eye_dist > 0:
            scale = photo_eye_dist / avatar_eye_dist
        else:
            scale = 1.0
    else:
        scale = 1.0
    
    offset_x = photo_nose[0] - avatar_nose[0] * scale
    offset_y = photo_nose[1] - avatar_nose[1] * scale
    rotation = 0
    
    return scale, offset_x, offset_y, rotation


def color_match(source, target, mask):
    """Корректирует цвет source изображения под target в области mask."""
    mask_3d = mask.astype(np.float32) / 255.0
    mask_3d = np.stack([mask_3d] * 3, axis=-1)
    
    source_mean = np.mean(source * mask_3d, axis=(0, 1))
    target_mean = np.mean(target * mask_3d, axis=(0, 1))
    
    source_mean = np.where(source_mean == 0, 1, source_mean)
    color_scale = target_mean / source_mean
    
    corrected = source.astype(np.float32) * color_scale
    corrected = np.clip(corrected, 0, 255).astype(np.uint8)
    
    result = source.astype(np.float32) * (1 - mask_3d) + corrected.astype(np.float32) * mask_3d
    return np.clip(result, 0, 255).astype(np.uint8)


def apply_ken_burns_effect(frame, t, duration, zoom_start=1.0, zoom_end=1.1, pan_x=0, pan_y=0):
    """
    Применяет эффект Кен-Бёрнс (zoom + pan) к кадру.
    
    Args:
        frame: Кадр изображения
        t: Текущее время в секундах
        duration: Общая длительность видео
        zoom_start: Начальный масштаб
        zoom_end: Конечный масштаб
        pan_x: Горизонтальное смещение (пиксели)
        pan_y: Вертикальное смещение (пиксели)
    """
    progress = t / duration if duration > 0 else 0
    current_zoom = zoom_start + (zoom_end - zoom_start) * progress
    current_pan_x = pan_x * progress
    current_pan_y = pan_y * progress
    
    h, w = frame.shape[:2]
    
    # Применяем zoom (обрезаем и масштабируем)
    new_w = int(w / current_zoom)
    new_h = int(h / current_zoom)
    
    start_x = max(0, min(w - new_w, (w - new_w) // 2 + int(current_pan_x)))
    start_y = max(0, min(h - new_h, (h - new_h) // 2 + int(current_pan_y)))
    
    end_x = min(w, start_x + new_w)
    end_y = min(h, start_y + new_h)
    cropped = frame[start_y:end_y, start_x:end_x]
    
    # Масштабируем обратно до исходного размера
    if cropped.size > 0:
        resized = cv2.resize(cropped, (w, h), interpolation=cv2.INTER_LINEAR)
        return resized
    else:
        return frame


def apply_camera_shake(frame, t, intensity=2.0, frequency=0.5, seed=42):
    """
    Применяет легкое движение камеры (camera shake) к кадру.
    
    Args:
        frame: Кадр изображения
        t: Текущее время в секундах
        intensity: Интенсивность движения (пиксели)
        frequency: Частота изменений (изменения в секунду)
        seed: Seed для воспроизводимости
    """
    # Генерируем плавные смещения
    num_keyframes = int(t * frequency) + 2
    np.random.seed(seed)
    
    # Генерируем ключевые точки со случайными смещениями
    keyframes_x = []
    keyframes_y = []
    for i in range(num_keyframes):
        keyframes_x.append(np.random.uniform(-intensity, intensity))
        keyframes_y.append(np.random.uniform(-intensity, intensity))
    
    # Вычисляем индекс ключевых кадров
    frame_idx = int(t * frequency)
    if frame_idx >= len(keyframes_x) - 1:
        frame_idx = len(keyframes_x) - 2
    
    # Линейная интерполяция между ключевыми кадрами
    local_progress = (t * frequency) - frame_idx
    offset_x = keyframes_x[frame_idx] * (1 - local_progress) + keyframes_x[frame_idx + 1] * local_progress
    offset_y = keyframes_y[frame_idx] * (1 - local_progress) + keyframes_y[frame_idx + 1] * local_progress
    
    h, w = frame.shape[:2]
    
    # Создаем матрицу трансформации
    M = np.float32([[1, 0, offset_x], [0, 1, offset_y]])
    
    # Применяем смещение
    shifted = cv2.warpAffine(frame, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
    
    return shifted, offset_x, offset_y


def composite_video_with_animated_photo(
    avatar_video_path: str,
    photo_path: str,
    output_path: str = None,
    feather_size: int = 60,
    expand_factor: float = 2.3,
    use_color_matching: bool = True,
    ken_burns_zoom: float = 0.1,
    ken_burns_pan_x: float = 20,
    ken_burns_pan_y: float = -10,
    camera_shake_intensity: float = 2.0,
    track_face_per_frame: bool = True
):
    """
    Накладывает видео с аватаром на анимированное фото с эффектами Кен-Бёрнс и движения камеры.
    """
    print("=" * 70)
    print("БЕСШОВНЫЙ КОМПОЗИТИНГ: ВИДЕО АВАТАРА НА АНИМИРОВАННОЕ ФОТО")
    print("=" * 70)
    print()
    
    # Проверяем файлы
    if not os.path.exists(avatar_video_path):
        print(f"❌ Видео с аватаром не найдено: {avatar_video_path}")
        return None
    
    if not os.path.exists(photo_path):
        print(f"❌ Фото не найдено: {photo_path}")
        return None
    
    print(f"👤 Видео с аватаром: {avatar_video_path}")
    print(f"🖼️  Фото: {photo_path}")
    print()
    
    # Загружаем видео и фото
    print("📂 Загрузка файлов...")
    avatar_clip = VideoFileClip(avatar_video_path)
    photo_image = cv2.imread(photo_path)
    photo_image = cv2.cvtColor(photo_image, cv2.COLOR_BGR2RGB)
    
    video_duration = avatar_clip.duration
    avatar_size = avatar_clip.size
    photo_h, photo_w = photo_image.shape[:2]
    
    print(f"   Аватар: {avatar_size[0]}x{avatar_size[1]}, длительность: {video_duration:.2f} сек")
    print(f"   Фото: {photo_w}x{photo_h}")
    print()
    
    # Параметры эффектов
    zoom_start = 1.0
    zoom_end = 1.0 + ken_burns_zoom
    
    print("🎬 Параметры эффектов:")
    print(f"   Кен-Бёрнс: zoom {zoom_start:.2f} → {zoom_end:.2f}, pan=({ken_burns_pan_x}, {ken_burns_pan_y})")
    print(f"   Движение камеры: интенсивность={camera_shake_intensity}px")
    print()
    
    # Детектируем лица и получаем landmarks
    print("🔍 Детекция лиц и ключевых точек...")
    avatar_first_frame = avatar_clip.get_frame(0)
    
    avatar_landmarks = None
    if MEDIAPIPE_AVAILABLE:
        avatar_landmarks = get_face_landmarks_mediapipe(avatar_first_frame)
    
    avatar_face_bbox = detect_face_opencv(avatar_first_frame)
    if not avatar_face_bbox:
        print("❌ Лицо в видео с аватаром не найдено!")
        return None
    
    photo_landmarks = None
    if MEDIAPIPE_AVAILABLE:
        photo_landmarks = get_face_landmarks_mediapipe(photo_image)
    
    photo_face_bbox = detect_face_opencv(photo_image)
    if not photo_face_bbox:
        print("❌ Лицо на фото не найдено!")
        return None
    
    print(f"✅ Лицо в аватаре: {avatar_face_bbox}")
    print(f"✅ Лицо на фото: {photo_face_bbox}")
    if avatar_landmarks:
        print("✅ MediaPipe landmarks найдены для аватара")
    if photo_landmarks:
        print("✅ MediaPipe landmarks найдены для фото")
    print()
    
    # Вычисляем параметры выравнивания (базовые, без учета движения)
    print("⚙️  Вычисление параметров композитинга...")
    
    if avatar_landmarks and photo_landmarks:
        scale, base_offset_x, base_offset_y, rotation = align_faces_by_landmarks(avatar_landmarks, photo_landmarks)
        if scale is None:
            scale = 1.0
        print(f"   Выравнивание по landmarks: scale={scale:.2f}, base_offset=({base_offset_x:.0f}, {base_offset_y:.0f})")
    else:
        ax, ay, aw, ah = avatar_face_bbox
        px, py, pw, ph = photo_face_bbox
        
        scale = pw / aw if aw > 0 else 1.0
        avatar_face_center_x = ax + aw // 2
        avatar_face_center_y = ay + ah // 2
        photo_face_center_x = px + pw // 2
        photo_face_center_y = py + ph // 2
        
        base_offset_x = photo_face_center_x - avatar_face_center_x * scale
        base_offset_y = photo_face_center_y - avatar_face_center_y * scale
        rotation = 0
        print(f"   Выравнивание по bbox: scale={scale:.2f}, base_offset=({base_offset_x:.0f}, {base_offset_y:.0f})")
    
    print(f"   Параметры маски: expand_factor={expand_factor}, feather_size={feather_size}")
    print()
    
    # Вычисляем базовую позицию лица на исходном фото
    if avatar_landmarks and photo_landmarks:
        photo_face_center_x = photo_landmarks.get('nose_tip', (photo_w // 2, photo_h // 2))[0]
        photo_face_center_y = photo_landmarks.get('nose_tip', (photo_w // 2, photo_h // 2))[1]
    else:
        px, py, pw, ph = photo_face_bbox
        photo_face_center_x = px + pw // 2
        photo_face_center_y = py + ph // 2
    
    print(f"   Базовая позиция лица на фото: ({photo_face_center_x}, {photo_face_center_y})")
    print()
    
    # Создаем функцию для обработки каждого кадра
    print("🎨 Создание композиции с эффектами...")
    
    use_mediapipe = MEDIAPIPE_AVAILABLE
    if use_mediapipe:
        print("   Используется MediaPipe для точной сегментации")
    else:
        print("   Используется упрощенный метод")
    
    def process_frame(t):
        # Получаем кадр аватара
        avatar_frame = avatar_clip.get_frame(t)
        
        # Создаем маску лица
        if use_mediapipe:
            segmentation_mask = remove_background_mediapipe_precise(avatar_frame)
            face_mask = create_precise_face_mask(
                avatar_frame, 
                avatar_landmarks, 
                avatar_face_bbox, 
                expand_factor
            )
            
            if segmentation_mask is not None:
                combined_mask = cv2.bitwise_and(segmentation_mask, face_mask)
            else:
                combined_mask = face_mask
        else:
            combined_mask = create_precise_face_mask(
                avatar_frame, 
                None, 
                avatar_face_bbox, 
                expand_factor
            )
        
        # Применяем размытие для мягких краев
        blur_kernel = feather_size * 2 + 1
        combined_mask = cv2.GaussianBlur(combined_mask, (blur_kernel, blur_kernel), 0)
        
        # Масштабируем аватар и маску синхронно
        if scale != 1.0:
            new_w = int(avatar_size[0] * scale)
            new_h = int(avatar_size[1] * scale)
            avatar_frame = cv2.resize(avatar_frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
            combined_mask = cv2.resize(combined_mask, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        
        # Убеждаемся, что размеры совпадают перед нормализацией
        avatar_h, avatar_w = avatar_frame.shape[:2]
        mask_h, mask_w = combined_mask.shape[:2]
        if (mask_h, mask_w) != (avatar_h, avatar_w):
            combined_mask = cv2.resize(combined_mask, (avatar_w, avatar_h), interpolation=cv2.INTER_LINEAR)
        
        # Нормализуем маску
        mask_normalized = combined_mask.astype(np.float32) / 255.0
        mask_normalized = np.power(mask_normalized, 0.5)
        mask_3d = np.stack([mask_normalized] * 3, axis=-1)
        
        # Применяем эффекты к фону
        animated_photo = photo_image.copy()
        
        # Кен-Бёрнс эффект
        animated_photo = apply_ken_burns_effect(
            animated_photo, t, video_duration,
            zoom_start, zoom_end, ken_burns_pan_x, ken_burns_pan_y
        )
        
        # Движение камеры
        if camera_shake_intensity > 0:
            animated_photo, shake_x, shake_y = apply_camera_shake(
                animated_photo, t, camera_shake_intensity
            )
        else:
            shake_x, shake_y = 0, 0
        
        # Вычисляем позицию аватара с учетом движения фона
        if track_face_per_frame:
            # Точное отслеживание: детектируем лицо на анимированном фоне в каждом кадре
            # Это медленнее, но точнее
            animated_face = detect_face_opencv(animated_photo)
            if animated_face:
                afx, afy, afw, afh = animated_face
                final_face_x = afx + afw // 2
                final_face_y = afy + afh // 2
            else:
                # Fallback на математическую модель
                progress = t / video_duration if video_duration > 0 else 0
                current_zoom = zoom_start + (zoom_end - zoom_start) * progress
                center_x = photo_w // 2
                center_y = photo_h // 2
                face_offset_from_center_x = photo_face_center_x - center_x
                face_offset_from_center_y = photo_face_center_y - center_y
                zoomed_face_x = center_x + face_offset_from_center_x / current_zoom
                zoomed_face_y = center_y + face_offset_from_center_y / current_zoom
                final_face_x = zoomed_face_x + ken_burns_pan_x * progress + shake_x
                final_face_y = zoomed_face_y + ken_burns_pan_y * progress + shake_y
        else:
            # Используем точную математическую модель трансформации
            progress = t / video_duration if video_duration > 0 else 0
            current_zoom = zoom_start + (zoom_end - zoom_start) * progress
            
            # Вычисляем, как трансформируется позиция лица при применении эффектов
            original_face_x = photo_face_center_x
            original_face_y = photo_face_center_y
            
            # Центр изображения
            center_x = photo_w // 2
            center_y = photo_h // 2
            
            # При Кен-Бёрнс zoom: изображение обрезается от центра и масштабируется
            face_offset_from_center_x = original_face_x - center_x
            face_offset_from_center_y = original_face_y - center_y
            
            # При zoom позиция смещается к центру (делится на zoom)
            zoomed_face_x = center_x + face_offset_from_center_x / current_zoom
            zoomed_face_y = center_y + face_offset_from_center_y / current_zoom
            
            # Применяем pan эффект (линейное смещение)
            panned_face_x = zoomed_face_x + ken_burns_pan_x * progress
            panned_face_y = zoomed_face_y + ken_burns_pan_y * progress
            
            # Применяем движение камеры
            final_face_x = panned_face_x + shake_x
            final_face_y = panned_face_y + shake_y
        
        # Вычисляем позицию центра лица аватара после масштабирования
        if avatar_landmarks and avatar_landmarks.get('nose_tip'):
            avatar_nose_x, avatar_nose_y = avatar_landmarks['nose_tip']
        else:
            ax, ay, aw, ah = avatar_face_bbox
            avatar_nose_x = ax + aw // 2
            avatar_nose_y = ay + ah // 2
        
        # Масштабированная позиция носа аватара
        scaled_avatar_nose_x = avatar_nose_x * scale
        scaled_avatar_nose_y = avatar_nose_y * scale
        
        # Позиция аватара: выравниваем нос аватара с вычисленной позицией лица на анимированном фоне
        pos_x = int(final_face_x - scaled_avatar_nose_x)
        pos_y = int(final_face_y - scaled_avatar_nose_y)
        
        # Создаем результат на основе анимированного фото
        result = animated_photo.copy()
        
        # Обрезаем если нужно, убеждаясь что все массивы имеют одинаковые размеры
        avatar_h, avatar_w = avatar_frame.shape[:2]
        start_x = max(0, pos_x)
        start_y = max(0, pos_y)
        end_x = min(photo_w, pos_x + avatar_w)
        end_y = min(photo_h, pos_y + avatar_h)
        
        # Вычисляем размеры обрезанной области
        crop_w = end_x - start_x
        crop_h = end_y - start_y
        
        # Обрезаем все массивы синхронно
        crop_x_start = -pos_x if pos_x < 0 else 0
        crop_y_start = -pos_y if pos_y < 0 else 0
        crop_x_end = min(avatar_w, crop_x_start + crop_w)
        crop_y_end = min(avatar_h, crop_y_start + crop_h)
        
        # Обрезаем avatar_frame, mask_3d и combined_mask одновременно
        avatar_frame = avatar_frame[crop_y_start:crop_y_end, crop_x_start:crop_x_end]
        mask_3d = mask_3d[crop_y_start:crop_y_end, crop_x_start:crop_x_end]
        # Обрезаем combined_mask для color_match (должен иметь тот же размер, что и avatar_frame до обрезки)
        combined_mask_cropped = combined_mask[crop_y_start:crop_y_end, crop_x_start:crop_x_end]
        
        # Убеждаемся, что размеры совпадают
        final_h, final_w = avatar_frame.shape[:2]
        if mask_3d.shape[:2] != (final_h, final_w):
            mask_3d = cv2.resize(mask_3d, (final_w, final_h), interpolation=cv2.INTER_LINEAR)
        if combined_mask_cropped.shape[:2] != (final_h, final_w):
            combined_mask_cropped = cv2.resize(combined_mask_cropped, (final_w, final_h), interpolation=cv2.INTER_LINEAR)
        
        # Применяем цветовую коррекцию если нужно
        if use_color_matching:
            bg_region = result[start_y:start_y+final_h, start_x:start_x+final_w]
            if bg_region.shape == avatar_frame.shape:
                avatar_frame = color_match(avatar_frame, bg_region, combined_mask_cropped)
        
        # Накладываем аватар
        bg_region = result[start_y:start_y+avatar_frame.shape[0], start_x:start_x+avatar_frame.shape[1]]
        
        if bg_region.shape == avatar_frame.shape:
            blended = bg_region.astype(np.float32) * (1 - mask_3d) + avatar_frame.astype(np.float32) * mask_3d
            blended = np.clip(blended, 0, 255).astype(np.uint8)
            result[start_y:start_y+avatar_frame.shape[0], start_x:start_x+avatar_frame.shape[1]] = blended
        
        return result
    
    # Создаем видео из фото
    photo_clip = ImageClip(photo_image, duration=video_duration)
    
    # Создаем финальный клип
    final_clip = photo_clip.fl(lambda get_frame, t: process_frame(t), apply_to=['video'])
    
    # Округляем размеры до четных
    final_w, final_h = photo_w, photo_h
    if final_w % 2 != 0:
        final_w = final_w - 1
    if final_h % 2 != 0:
        final_h = final_h - 1
    
    if final_w != photo_w or final_h != photo_h:
        final_clip = final_clip.resize((final_w, final_h))
    
    # Добавляем аудио из видео аватара
    if avatar_clip.audio is not None:
        audio = avatar_clip.audio.subclip(0, video_duration)
        final_clip = final_clip.set_audio(audio)
    
    # Определяем путь для сохранения
    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = f"composite_animated_{timestamp}.mp4"
    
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
            fps=avatar_clip.fps,
            preset='medium',
            bitrate='5000k',
            threads=4,
            write_logfile=False,
            temp_audiofile='temp-audio.m4a',
            remove_temp=True,
            ffmpeg_params=[
                '-movflags', '+faststart',
                '-pix_fmt', 'yuv420p',
                '-profile:v', 'high',
                '-level', '4.0',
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
        avatar_clip.close()
        photo_clip.close()
        if 'final_clip' in locals():
            final_clip.close()


def main():
    parser = argparse.ArgumentParser(
        description='Композитинг видео аватара на анимированное фото с эффектами',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры:
  python composite_video_with_animated_photo.py workflow/temp/20251123_200445
  python composite_video_with_animated_photo.py workflow/temp/20251123_200445 final.mp4
  python composite_video_with_animated_photo.py workflow/temp/20251123_200445 final.mp4 --ken-burns-zoom 0.15 --camera-shake 3.0
        """
    )
    
    parser.add_argument('folder', help='Путь к папке с файлами (avatar_video.mp4 и фото)')
    parser.add_argument('output', nargs='?', help='Путь для сохранения результата (опционально)')
    parser.add_argument('--ken-burns-zoom', type=float, default=0.1,
                        help='Величина zoom для эффекта Кен-Бёрнс (по умолчанию: 0.1)')
    parser.add_argument('--ken-burns-pan-x', type=float, default=20,
                        help='Горизонтальное смещение для Кен-Бёрнс в пикселях (по умолчанию: 20)')
    parser.add_argument('--ken-burns-pan-y', type=float, default=-10,
                        help='Вертикальное смещение для Кен-Бёрнс в пикселях (по умолчанию: -10)')
    parser.add_argument('--camera-shake', type=float, default=2.0,
                        help='Интенсивность движения камеры в пикселях (по умолчанию: 2.0, 0 для отключения)')
    parser.add_argument('--no-track-per-frame', action='store_true',
                        help='Отключить отслеживание лица в каждом кадре (быстрее, но менее точно)')
    
    args = parser.parse_args()
    
    folder_path = Path(args.folder)
    
    if not folder_path.exists():
        print(f"❌ Папка не найдена: {folder_path}")
        sys.exit(1)
    
    # Ищем файлы в папке
    avatar_video = folder_path / "avatar_video.mp4"
    photo_file = folder_path / "Anna.jpg"
    
    # Если Anna.jpg не найден, ищем любой .jpg файл
    if not photo_file.exists():
        jpg_files = list(folder_path.glob("*.jpg")) + list(folder_path.glob("*.JPG"))
        if jpg_files:
            photo_file = jpg_files[0]
            print(f"⚠️  Anna.jpg не найден, используется: {photo_file.name}")
        else:
            print(f"❌ Файл фото (.jpg) не найден в папке: {folder_path}")
            sys.exit(1)
    
    if not avatar_video.exists():
        print(f"❌ Файл avatar_video.mp4 не найден в папке: {folder_path}")
        sys.exit(1)
    
    print(f"📁 Папка: {folder_path}")
    print(f"👤 Аватар: {avatar_video}")
    print(f"🖼️  Фото: {photo_file}")
    print()
    
    # Запускаем композитинг
    result = composite_video_with_animated_photo(
        avatar_video_path=str(avatar_video),
        photo_path=str(photo_file),
        output_path=args.output,
        feather_size=60,
        expand_factor=2.3,
        use_color_matching=True,
        ken_burns_zoom=args.ken_burns_zoom,
        ken_burns_pan_x=args.ken_burns_pan_x,
        ken_burns_pan_y=args.ken_burns_pan_y,
        camera_shake_intensity=args.camera_shake,
        track_face_per_frame=not args.no_track_per_frame
    )
    
    if not result:
        sys.exit(1)


if __name__ == "__main__":
    main()

