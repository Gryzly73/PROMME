#!/usr/bin/env python3
"""
Генерация talking avatar через Hedra API.

Использование:
    python generate_video_openai.py <image.jpg> <audio.mp3> [output.mp4]
"""

import sys
import os
from pathlib import Path
import requests
import json
import time

# --- Проверяем Python и пути пакетов ---
print("Python executable:", sys.executable)
print("sys.path:", sys.path)

# --- Импорт pydub (опционально) ---
try:
    from pydub import AudioSegment
    HAS_PYDUB = True
except ImportError:
    HAS_PYDUB = False
    # Пробуем альтернативу - mutagen для MP3
    try:
        from mutagen.mp3 import MP3
        from mutagen import File
        HAS_MUTAGEN = True
    except ImportError:
        HAS_MUTAGEN = False

# --- Загрузка API ключа из .env ---
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / "config" / ".env"
    load_dotenv(env_path)
except:
    pass

HEDRA_API = "https://api.hedra.com/v1"
API_KEY = os.getenv("HEDRA_API_KEY")
HEADERS = {"Authorization": f"Bearer {API_KEY}"}

if not API_KEY:
    print("❌ HEDRA_API_KEY не найден. Установите в .env или как переменную окружения")
    sys.exit(1)

# --- Проверка аргументов ---
if len(sys.argv) < 3:
    print("Использование: python generate_video_openai.py <image.jpg> <audio.mp3> [output.mp4]")
    sys.exit(1)

image_path = sys.argv[1]
audio_path = sys.argv[2]
output_path = sys.argv[3] if len(sys.argv) > 3 else None

if not os.path.exists(image_path):
    print(f"❌ Файл не найден: {image_path}")
    sys.exit(1)
if not os.path.exists(audio_path):
    print(f"❌ Файл не найден: {audio_path}")
    sys.exit(1)

# --- Функция загрузки ассета ---
def upload_asset(file_path, asset_type):
    file_name = os.path.basename(file_path)
    print(f"📁 Создаём ассет '{file_name}' как {asset_type}…")

    url = f"{HEDRA_API}/media"
    with open(file_path, "rb") as f:
        files = {"file": (file_name, f)}
        data = {"type": asset_type}
        resp = requests.post(url, headers=HEADERS, files=files, data=data)

    if resp.status_code != 200 and resp.status_code != 201:
        raise RuntimeError(f"❌ Upload failed: {resp.status_code} {resp.text}")

    asset_id = resp.json().get("id")
    print(f"✅ Asset загружен: {asset_id}")
    return asset_id

# --- Функция получения длительности аудио ---
def get_audio_duration(path):
    if HAS_PYDUB:
        audio = AudioSegment.from_file(path)
        return len(audio) / 1000  # секунды
    elif HAS_MUTAGEN:
        audio_file = File(path)
        if audio_file is not None and hasattr(audio_file, 'info'):
            return audio_file.info.length
    # Если ничего не работает, возвращаем значение по умолчанию
    print("⚠️  Не удалось определить длительность аудио, используем значение по умолчанию: 10 секунд")
    return 10.0

# --- Функция генерации видео ---
def generate_video(image_id, audio_id, duration_sec):
    url = f"{HEDRA_API}/generations"
    payload = {
        "type": "video",
        "inputs": {
            "image_id": image_id,
            "audio_id": audio_id,
            "duration": int(duration_sec),
            "resolution": "720p",
            "text_prompt": "Generate talking avatar"
        }
    }
    resp = requests.post(url, headers=HEADERS, json=payload)
    if resp.status_code != 200 and resp.status_code != 201:
        raise RuntimeError(f"❌ Failed to start generation: {resp.status_code} {resp.text}")
    gen_id = resp.json().get("id")
    print(f"🎬 Генерация запущена, generation_id: {gen_id}")
    return gen_id

# --- Функция проверки статуса ---
def wait_for_video(gen_id, max_wait_sec=600):
    url = f"{HEDRA_API}/generations/{gen_id}"
    start = time.time()
    while time.time() - start < max_wait_sec:
        resp = requests.get(url, headers=HEADERS)
        if resp.status_code != 200:
            raise RuntimeError(f"❌ Status check failed: {resp.status_code} {resp.text}")
        data = resp.json()
        status = data.get("status")
        if status == "complete":
            video_url = data.get("output_url") or data.get("video_url")
            print(f"✅ Видео готово: {video_url}")
            return video_url
        elif status in ["error", "failed"]:
            raise RuntimeError(f"❌ Генерация не удалась: {data}")
        print(f"⏳ Статус: {status}, ждём 5 сек…")
        time.sleep(5)
    raise TimeoutError("❌ Превышено время ожидания генерации")

# --- Функция скачивания видео ---
def download_video(url, path):
    if not path:
        path = f"hedra_video.mp4"
    print(f"📥 Скачиваем видео в {path}…")
    resp = requests.get(url, stream=True)
    resp.raise_for_status()
    with open(path, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            f.write(chunk)
    print(f"✅ Скачано: {os.path.abspath(path)}")
    return path

# --- Основной процесс ---
def main():
    img_id = upload_asset(image_path, "image")
    audio_id = upload_asset(audio_path, "audio")
    duration = get_audio_duration(audio_path)
    gen_id = generate_video(img_id, audio_id, duration)
    video_url = wait_for_video(gen_id)
    download_video(video_url, output_path)

if __name__ == "__main__":
    main()
