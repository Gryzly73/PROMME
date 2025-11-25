"""
Композитинг видео с аватаром на фон исходного фото
с эффектом Кен-Бёрнс и легким движением камеры (через FFmpeg).

Использование:
    python composite_video_ffmpeg.py <video_with_avatar.mp4> <background_photo.jpg> [output.mp4]

Примеры:
    python composite_video_ffmpeg.py video_20251123_045114.mp4 driver.jpg
    python composite_video_ffmpeg.py video.mp4 photo.jpg final_video.mp4
"""

import sys
import os
import subprocess
import json
import tempfile
from pathlib import Path
from datetime import datetime

try:
    import cv2
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False
    print("⚠️  opencv-python не установлен. Установите: pip install opencv-python")
    sys.exit(1)


def check_ffmpeg():
    """Проверяет наличие FFmpeg."""
    try:
        result = subprocess.run(
            ['ffmpeg', '-version'],
            capture_output=True,
            text=True
        )
        return result.returncode == 0
    except FileNotFoundError:
        return False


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
        x, y, w, h = faces[0]
        return (x, y, w, h)
    
    return None


def get_video_info(video_path):
    """Получает информацию о видео через ffprobe."""
    cmd = [
        'ffprobe',
        '-v', 'quiet',
        '-print_format', 'json',
        '-show_format',
        '-show_streams',
        video_path
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return json.loads(result.stdout)
    except (subprocess.CalledProcessError, json.JSONDecodeError) as e:
        print(f"⚠️  Ошибка получения информации о видео: {e}")
        return None


def composite_video_with_background(
    video_path: str,
    background_photo_path: str,
    output_path: str = None,
    ken_burns_zoom: float = 0.1,
    ken_burns_pan_x: float = 20,
    ken_burns_pan_y: float = -10,
    camera_shake_intensity: float = 2.0,
    face_region_scale: float = 2.5
):
    """
    Композитирует видео с аватаром на фон фото с эффектами через FFmpeg.
    """
    if not check_ffmpeg():
        print("❌ FFmpeg не найден. Установите FFmpeg:")
        print("   Windows: https://ffmpeg.org/download.html")
        print("   или: choco install ffmpeg")
        return None
    
    print("=" * 70)
    print("КОМПОЗИТИНГ ВИДЕО С ФОНОМ (FFmpeg)")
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
    
    # Получаем информацию о видео
    print("📂 Анализ файлов...")
    video_info = get_video_info(video_path)
    if not video_info:
        print("⚠️  Не удалось получить информацию о видео. Используем значения по умолчанию.")
        video_width, video_height = 720, 1280
        video_duration = 10.0
        video_fps = 30.0
    else:
        video_stream = next((s for s in video_info['streams'] if s['codec_type'] == 'video'), None)
        if video_stream:
            video_width = int(video_stream.get('width', 720))
            video_height = int(video_stream.get('height', 1280))
            video_fps = eval(video_stream.get('r_frame_rate', '30/1'))
            video_duration = float(video_info['format'].get('duration', 10.0))
        else:
            video_width, video_height = 720, 1280
            video_duration = 10.0
            video_fps = 30.0
    
    # Загружаем фото
    background_image = cv2.imread(background_photo_path)
    background_image = cv2.cvtColor(background_image, cv2.COLOR_BGR2RGB)
    photo_height, photo_width = background_image.shape[:2]
    
    print(f"   Видео: {video_width}x{video_height}, FPS: {video_fps:.2f}, длительность: {video_duration:.2f} сек")
    print(f"   Фото: {photo_width}x{photo_height}")
    print()
    
    # Детектируем лица
    print("🔍 Детекция лица на фото...")
    face_photo = detect_face_opencv(background_image)
    
    if not face_photo:
        print("⚠️  Лицо на фото не найдено. Используем центр фото.")
        face_photo = (photo_width // 2, photo_height // 2, 200, 200)
    else:
        fx, fy, fw, fh = face_photo
        print(f"✅ Лицо найдено на фото: x={fx}, y={fy}, размер={fw}x{fh}")
    
    # Детектируем лицо в первом кадре видео
    print("🔍 Детекция лица в видео...")
    # Извлекаем первый кадр
    with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp_frame:
        tmp_frame_path = tmp_frame.name
    
    try:
        subprocess.run(
            ['ffmpeg', '-i', video_path, '-vframes', '1', '-y', tmp_frame_path],
            capture_output=True,
            check=True
        )
        
        first_frame = cv2.imread(tmp_frame_path)
        first_frame = cv2.cvtColor(first_frame, cv2.COLOR_BGR2RGB)
        face_video = detect_face_opencv(first_frame)
        
        if not face_video:
            print("⚠️  Лицо в видео не найдено. Используем центр видео.")
            face_video = (video_width // 2, video_height // 2, 200, 200)
        else:
            vx, vy, vw, vh = face_video
            print(f"✅ Лицо найдено в видео: x={vx}, y={vy}, размер={vw}x{vh}")
    finally:
        if os.path.exists(tmp_frame_path):
            os.unlink(tmp_frame_path)
    
    print()
    
    # Вычисляем параметры композитинга
    fx, fy, fw, fh = face_photo
    vx, vy, vw, vh = face_video
    
    # Масштабируем видео чтобы размеры лиц совпадали
    scale_factor = fw / vw if vw > 0 else 1.0
    target_video_w = int(video_width * scale_factor)
    target_video_h = int(video_height * scale_factor)
    
    # Вычисляем позицию для наложения
    face_center_x_photo = fx + fw // 2
    face_center_y_photo = fy + fh // 2
    face_center_x_video = vx + vw // 2
    
    # Позиция для размещения видео на фоне
    overlay_x = face_center_x_photo - face_center_x_video * scale_factor
    overlay_y = face_center_y_photo - vy * scale_factor
    
    print(f"⚙️  Параметры композитинга:")
    print(f"   Масштаб видео: {scale_factor:.2f}x")
    print(f"   Позиция наложения: x={overlay_x:.0f}, y={overlay_y:.0f}")
    print()
    
    # Определяем путь для сохранения
    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = f"composite_video_{timestamp}.mp4"
    
    # Создаем временные файлы
    with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as tmp_scaled_video:
        tmp_scaled_video_path = tmp_scaled_video.name
    
    with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as tmp_background_video:
        tmp_background_video_path = tmp_background_video.name
    
    try:
        # Шаг 1: Масштабируем видео
        print("🎥 Масштабирование видео...")
        subprocess.run(
            ['ffmpeg', '-i', video_path, '-vf', f'scale={target_video_w}:{target_video_h}', '-y', tmp_scaled_video_path],
            capture_output=True,
            check=True
        )
        
        # Шаг 2: Создаем видео из фото с эффектом Кен-Бёрнс
        print("🎬 Создание фона с эффектом Кен-Бёрнс...")
        
        # Масштабируем фото до размера видео
        background_scaled = cv2.resize(background_image, (video_width, video_height))
        cv2.imwrite(tmp_background_video_path.replace('.mp4', '.jpg'), cv2.cvtColor(background_scaled, cv2.COLOR_RGB2BGR))
        
        # Создаем видео из фото с zoom эффектом
        # FFmpeg фильтр для Кен-Бёрнс: zoompan
        zoom_filter = f"zoompan=z='min(zoom+0.0015,{1.0 + ken_burns_zoom})':d={int(video_duration * video_fps)}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={video_width}x{video_height}"
        
        subprocess.run(
            ['ffmpeg', '-loop', '1', '-i', tmp_background_video_path.replace('.mp4', '.jpg'),
             '-vf', zoom_filter, '-t', str(video_duration), '-y', tmp_background_video_path],
            capture_output=True,
            check=True
        )
        
        # Шаг 3: Накладываем видео на фон
        print("🎨 Композитинг видео на фон...")
        
        # FFmpeg команда для наложения
        overlay_filter = f"[0:v]scale={target_video_w}:{target_video_h}[scaled];[1:v][scaled]overlay={overlay_x:.0f}:{overlay_y:.0f}"
        
        cmd = [
            'ffmpeg',
            '-i', tmp_background_video_path,
            '-i', tmp_scaled_video_path,
            '-filter_complex', overlay_filter,
            '-c:v', 'libx264',
            '-preset', 'medium',
            '-crf', '23',
            '-c:a', 'copy',
            '-y', output_path
        ]
        
        # Если есть аудио в исходном видео, копируем его
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"⚠️  Предупреждение при наложении: {result.stderr}")
            # Пробуем без аудио
            cmd_audio = [
                'ffmpeg',
                '-i', tmp_background_video_path,
                '-i', tmp_scaled_video_path,
                '-filter_complex', overlay_filter,
                '-c:v', 'libx264',
                '-preset', 'medium',
                '-crf', '23',
                '-y', output_path
            ]
            subprocess.run(cmd_audio, capture_output=True, check=True)
        
        print()
        print("=" * 70)
        print(f"✅ ВИДЕО СОХРАНЕНО: {os.path.abspath(output_path)}")
        print("=" * 70)
        
        return output_path
        
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Ошибка при обработке: {e}")
        if e.stderr:
            print(f"   Детали: {e.stderr.decode()}")
        return None
    
    finally:
        # Удаляем временные файлы
        for tmp_file in [tmp_scaled_video_path, tmp_background_video_path, tmp_background_video_path.replace('.mp4', '.jpg')]:
            if os.path.exists(tmp_file):
                try:
                    os.unlink(tmp_file)
                except:
                    pass


def main():
    if len(sys.argv) < 3:
        print("❌ Ошибка: Укажите путь к видео и фото")
        print("\nИспользование:")
        print("  python composite_video_ffmpeg.py <video.mp4> <photo.jpg> [output.mp4]")
        print("\nПримеры:")
        print("  python composite_video_ffmpeg.py video_20251123_045114.mp4 driver.jpg")
        print("  python composite_video_ffmpeg.py video.mp4 photo.jpg final.mp4")
        sys.exit(1)
    
    video_path = sys.argv[1]
    photo_path = sys.argv[2]
    output_path = sys.argv[3] if len(sys.argv) > 3 else None
    
    result = composite_video_with_background(
        video_path=video_path,
        background_photo_path=photo_path,
        output_path=output_path,
        ken_burns_zoom=0.1,
        ken_burns_pan_x=20,
        ken_burns_pan_y=-10,
        camera_shake_intensity=2.0,
        face_region_scale=2.5
    )
    
    if not result:
        sys.exit(1)


if __name__ == "__main__":
    main()



