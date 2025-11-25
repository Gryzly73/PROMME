"""
Автономный скрипт для бесшовного композитинга видео аватара на статичное фото.

Использование:
    python composite_video_with_photo.py <путь_к_папке> [output.mp4]
    
Примеры:
    python composite_video_with_photo.py workflow/temp/20251123_200445
    python composite_video_with_photo.py workflow/temp/20251123_200445 final_video.mp4
"""

import sys
import os
import numpy as np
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
            # Нос (кончик носа)
            nose_tip = points.get(4, None)
            # Подбородок
            chin = points.get(152, None)
            # Левый глаз (центр)
            left_eye = points.get(33, None)
            # Правый глаз (центр)
            right_eye = points.get(263, None)
            # Левый уголок рта
            mouth_left = points.get(61, None)
            # Правый уголок рта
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
    """
    Создает точную маску лица на основе MediaPipe landmarks или bbox.
    """
    h, w = frame.shape[:2]
    mask = np.zeros((h, w), dtype=np.uint8)
    
    if landmarks and landmarks.get('all_points'):
        # Используем MediaPipe landmarks для создания точной маски
        points = landmarks['all_points']
        
        # Создаем контур лица из ключевых точек
        # Используем точки контура лица (примерно индексы 0-16 для нижней части лица)
        face_contour_indices = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26]
        forehead_indices = [10, 151, 9, 10, 151, 337, 299, 333, 298, 301, 368, 264, 447, 366, 401, 435, 410, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
        
        # Собираем точки контура
        contour_points = []
        for idx in face_contour_indices:
            if idx in points:
                contour_points.append(points[idx])
        
        # Добавляем точки лба для полного контура
        for idx in [10, 151, 9, 10]:
            if idx in points:
                contour_points.append(points[idx])
        
        if len(contour_points) > 3:
            # Создаем маску из контура
            pts = np.array(contour_points, dtype=np.int32)
            cv2.fillPoly(mask, [pts], 255)
            
            # Расширяем маску для захвата прически
            kernel = np.ones((int(h * 0.05), int(w * 0.05)), np.uint8)
            mask = cv2.dilate(mask, kernel, iterations=2)
        else:
            # Fallback на эллиптическую маску
            if face_bbox:
                fx, fy, fw, fh = face_bbox
                center_x = fx + fw // 2
                center_y = fy + fh // 2
                axes = (int(fw * expand_factor // 2), int(fh * expand_factor * 1.3 // 2))
                cv2.ellipse(mask, (center_x, center_y), axes, 0, 0, 360, 255, -1)
    elif face_bbox:
        # Используем bbox для создания маски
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
        
        # Улучшаем маску: убираем шум и сглаживаем края
        mask = cv2.medianBlur(mask, 5)
        kernel = np.ones((3, 3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        return mask


def align_faces_by_landmarks(avatar_landmarks, photo_landmarks):
    """
    Вычисляет параметры трансформации для выравнивания лиц по ключевым точкам.
    Возвращает (scale, offset_x, offset_y, rotation).
    """
    if not avatar_landmarks or not photo_landmarks:
        return None, 0, 0, 0
    
    # Используем ключевые точки для выравнивания
    avatar_nose = avatar_landmarks.get('nose_tip')
    photo_nose = photo_landmarks.get('nose_tip')
    
    avatar_eye_left = avatar_landmarks.get('left_eye')
    avatar_eye_right = avatar_landmarks.get('right_eye')
    photo_eye_left = photo_landmarks.get('left_eye')
    photo_eye_right = photo_landmarks.get('right_eye')
    
    if not avatar_nose or not photo_nose:
        return None, 0, 0, 0
    
    # Вычисляем масштаб по расстоянию между глазами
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
    
    # Вычисляем смещение (центр носа)
    offset_x = photo_nose[0] - avatar_nose[0] * scale
    offset_y = photo_nose[1] - avatar_nose[1] * scale
    
    # Простое выравнивание без поворота (можно добавить позже)
    rotation = 0
    
    return scale, offset_x, offset_y, rotation


def color_match(source, target, mask):
    """
    Корректирует цвет source изображения под target в области mask.
    """
    # Простая цветовая коррекция на основе средних значений
    mask_3d = mask.astype(np.float32) / 255.0
    mask_3d = np.stack([mask_3d] * 3, axis=-1)
    
    # Вычисляем средние цвета в области маски
    source_mean = np.mean(source * mask_3d, axis=(0, 1))
    target_mean = np.mean(target * mask_3d, axis=(0, 1))
    
    # Избегаем деления на ноль
    source_mean = np.where(source_mean == 0, 1, source_mean)
    
    # Вычисляем коэффициенты коррекции
    color_scale = target_mean / source_mean
    
    # Применяем коррекцию только в области маски
    corrected = source.astype(np.float32) * color_scale
    corrected = np.clip(corrected, 0, 255).astype(np.uint8)
    
    # Смешиваем с исходным изображением
    result = source.astype(np.float32) * (1 - mask_3d) + corrected.astype(np.float32) * mask_3d
    return np.clip(result, 0, 255).astype(np.uint8)


def composite_video_with_photo(
    avatar_video_path: str,
    photo_path: str,
    output_path: str = None,
    feather_size: int = 60,
    expand_factor: float = 2.3,
    use_color_matching: bool = True
):
    """
    Накладывает видео с аватаром на статичное фото с бесшовным результатом.
    """
    print("=" * 70)
    print("БЕСШОВНЫЙ КОМПОЗИТИНГ: ВИДЕО АВАТАРА НА ФОТО")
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
    avatar_size = avatar_clip.size  # (width, height)
    photo_h, photo_w = photo_image.shape[:2]
    
    print(f"   Аватар: {avatar_size[0]}x{avatar_size[1]}, длительность: {video_duration:.2f} сек")
    print(f"   Фото: {photo_w}x{photo_h}")
    print()
    
    # Детектируем лица и получаем landmarks
    print("🔍 Детекция лиц и ключевых точек...")
    avatar_first_frame = avatar_clip.get_frame(0)
    
    # Получаем landmarks для аватара
    avatar_landmarks = None
    if MEDIAPIPE_AVAILABLE:
        avatar_landmarks = get_face_landmarks_mediapipe(avatar_first_frame)
    
    avatar_face_bbox = detect_face_opencv(avatar_first_frame)
    if not avatar_face_bbox:
        print("❌ Лицо в видео с аватаром не найдено!")
        return None
    
    # Получаем landmarks для фото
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
    
    # Вычисляем параметры выравнивания
    print("⚙️  Вычисление параметров композитинга...")
    
    if avatar_landmarks and photo_landmarks:
        # Используем landmarks для точного выравнивания
        scale, offset_x, offset_y, rotation = align_faces_by_landmarks(avatar_landmarks, photo_landmarks)
        if scale is None:
            scale = 1.0
        print(f"   Выравнивание по landmarks: scale={scale:.2f}, offset=({offset_x:.0f}, {offset_y:.0f})")
    else:
        # Fallback на простое выравнивание по bbox
        ax, ay, aw, ah = avatar_face_bbox
        px, py, pw, ph = photo_face_bbox
        
        scale = pw / aw if aw > 0 else 1.0
        avatar_face_center_x = ax + aw // 2
        avatar_face_center_y = ay + ah // 2
        photo_face_center_x = px + pw // 2
        photo_face_center_y = py + ph // 2
        
        offset_x = photo_face_center_x - avatar_face_center_x * scale
        offset_y = photo_face_center_y - avatar_face_center_y * scale
        rotation = 0
        print(f"   Выравнивание по bbox: scale={scale:.2f}, offset=({offset_x:.0f}, {offset_y:.0f})")
    
    print(f"   Параметры маски: expand_factor={expand_factor}, feather_size={feather_size}")
    print()
    
    # Создаем функцию для обработки каждого кадра
    print("🎨 Создание композиции...")
    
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
            # Используем MediaPipe для удаления фона
            segmentation_mask = remove_background_mediapipe_precise(avatar_frame)
            
            # Создаем точную маску лица на основе landmarks или bbox
            face_mask = create_precise_face_mask(
                avatar_frame, 
                avatar_landmarks, 
                avatar_face_bbox, 
                expand_factor
            )
            
            # Комбинируем маски
            if segmentation_mask is not None:
                combined_mask = cv2.bitwise_and(segmentation_mask, face_mask)
            else:
                combined_mask = face_mask
        else:
            # Упрощенный метод
            combined_mask = create_precise_face_mask(
                avatar_frame, 
                None, 
                avatar_face_bbox, 
                expand_factor
            )
        
        # Применяем размытие для мягких краев
        blur_kernel = feather_size * 2 + 1
        combined_mask = cv2.GaussianBlur(combined_mask, (blur_kernel, blur_kernel), 0)
        
        # Масштабируем аватар
        if scale != 1.0:
            new_w = int(avatar_size[0] * scale)
            new_h = int(avatar_size[1] * scale)
            avatar_frame = cv2.resize(avatar_frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
            combined_mask = cv2.resize(combined_mask, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        
        # Нормализуем маску
        mask_normalized = combined_mask.astype(np.float32) / 255.0
        mask_normalized = np.power(mask_normalized, 0.5)  # Более плавный переход
        mask_3d = np.stack([mask_normalized] * 3, axis=-1)
        
        # Вычисляем позицию
        pos_x = int(offset_x)
        pos_y = int(offset_y)
        
        # Создаем результат на основе фото
        result = photo_image.copy()
        
        # Обрезаем если нужно
        avatar_h, avatar_w = avatar_frame.shape[:2]
        start_x = max(0, pos_x)
        start_y = max(0, pos_y)
        end_x = min(photo_w, pos_x + avatar_w)
        end_y = min(photo_h, pos_y + avatar_h)
        
        if pos_x < 0:
            avatar_frame = avatar_frame[:, -pos_x:]
            mask_3d = mask_3d[:, -pos_x:]
            start_x = 0
        if pos_y < 0:
            avatar_frame = avatar_frame[-pos_y:, :]
            mask_3d = mask_3d[-pos_y:, :]
            start_y = 0
        
        avatar_crop_h, avatar_crop_w = avatar_frame.shape[:2]
        if end_x - start_x < avatar_crop_w:
            avatar_frame = avatar_frame[:, :end_x - start_x]
            mask_3d = mask_3d[:, :end_x - start_x]
        if end_y - start_y < avatar_crop_h:
            avatar_frame = avatar_frame[:end_y - start_y, :]
            mask_3d = mask_3d[:end_y - start_y, :]
        
        # Применяем цветовую коррекцию если нужно
        if use_color_matching:
            bg_region = result[start_y:start_y+avatar_frame.shape[0], start_x:start_x+avatar_frame.shape[1]]
            if bg_region.shape == avatar_frame.shape:
                avatar_frame = color_match(avatar_frame, bg_region, combined_mask)
        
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
        output_path = f"composite_photo_{timestamp}.mp4"
    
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
    if len(sys.argv) < 2:
        print("❌ Ошибка: Укажите путь к папке с файлами")
        print("\nИспользование:")
        print("  python composite_video_with_photo.py <путь_к_папке> [output.mp4]")
        print("\nПримеры:")
        print("  python composite_video_with_photo.py workflow/temp/20251123_200445")
        print("  python composite_video_with_photo.py workflow/temp/20251123_200445 final_video.mp4")
        sys.exit(1)
    
    folder_path = Path(sys.argv[1])
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    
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
    result = composite_video_with_photo(
        avatar_video_path=str(avatar_video),
        photo_path=str(photo_file),
        output_path=output_path,
        feather_size=60,      # Увеличенный размер для плавных переходов
        expand_factor=2.3,    # Для захвата головы + прически
        use_color_matching=True  # Цветовая коррекция для бесшовности
    )
    
    if not result:
        sys.exit(1)


if __name__ == "__main__":
    main()


