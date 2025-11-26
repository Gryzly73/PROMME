"""
Полный workflow Photo Avatars API:

1. Загрузить фотографию → image_asset_id
2. Создать photo avatar group и запустить обучение
3. Создать look (talking photo) и дождаться готовности
4. Загрузить аудио (или сгенерировать из текста)
5. Сгенерировать видео с talking_photo_id

⚠️  ВНИМАНИЕ:
    Photo Avatars API официально доступен только на тарифах,
    поддерживающих кастомные фото-аватары. Эндпоинты могут
    требовать Enterprise доступа. Скрипт аккуратно логирует
    ответы и подсказывает дальнейшие шаги.
"""

import os
import sys
import time
import json
import argparse
from pathlib import Path
from typing import Optional, Dict, Any

import requests
from dotenv import load_dotenv

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent

# Добавляем корневую папку для импорта общих модулей
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from core.generate_audio import generate_audio_with_elevenlabs
from core.generate_heygen_video import check_video_status

BASE_API = "https://api.heygen.com"
UPLOAD_API = "https://upload.heygen.com"


def auth_headers(api_key: str, json_body: bool = True) -> Dict[str, str]:
    headers = {"X-Api-Key": api_key}
    if json_body:
        headers["Content-Type"] = "application/json"
    return headers


def upload_asset(file_path: Path, api_key: str) -> Dict[str, str]:
    """
    Загрузка файла (фото или аудио) на upload.heygen.com.
    Возвращает словарь с asset_id и asset_url.
    """
    url = f"{UPLOAD_API}/v1/asset"
    content_type = None
    lower = file_path.suffix.lower()

    if lower in [".jpg", ".jpeg", ".png", ".webp"]:
        content_type = "image/jpeg" if lower != ".png" else "image/png"
    elif lower in [".mp3", ".wav", ".m4a", ".ogg"]:
        content_type = "audio/mpeg"
    else:
        content_type = "application/octet-stream"

    headers = {"X-Api-Key": api_key, "Content-Type": content_type}

    with open(file_path, "rb") as f:
        resp = requests.post(url, headers=headers, data=f)

    resp.raise_for_status()
    data = resp.json().get("data", {})

    asset_id = data.get("id")
    if not asset_id:
        raise ValueError(f"Unexpected response when uploading asset: {resp.text}")

    return {"asset_id": asset_id, "asset_url": data.get("url", "")}


def request_with_variants(
    api_key: str,
    method: str,
    url_variants: list,
    payload_variants: list,
    *,
    expect_key: str,
    timeout: int = 30,
) -> Dict[str, Any]:
    """
    Универсальная функция, которая пробует несколько эндпоинтов и payload'ов.
    Возвращает JSON первого успешного ответа.
    """
    last_error = None
    for url in url_variants:
        for payload in payload_variants:
            try:
                if method == "POST":
                    resp = requests.post(
                        url,
                        headers=auth_headers(api_key),
                        json=payload,
                        timeout=timeout,
                    )
                elif method == "GET":
                    resp = requests.get(
                        url,
                        headers=auth_headers(api_key),
                        params=payload,
                        timeout=timeout,
                    )
                else:
                    raise ValueError(f"Unsupported method: {method}")

                if resp.status_code == 200:
                    data = resp.json()
                    if expect_key and expect_key not in json.dumps(data):
                        continue
                    return data
                else:
                    last_error = resp
            except requests.RequestException as e:
                last_error = e
                continue

    raise RuntimeError(
        f"All attempts failed. Last error: {getattr(last_error, 'text', str(last_error))}"
    )


def create_photo_avatar_group(
    api_key: str, image_asset_id: str, group_name: str
) -> str:
    """
    Создает группу photo avatar.
    Возвращает group_id (avatar_group_id).
    """
    url_variants = [
        f"{BASE_API}/v2/photo_avatar/group/create",
        f"{BASE_API}/v1/photo_avatar/group/create",
        f"{BASE_API}/v1/avatar_groups",
    ]

    payload_variants = [
        {
            "name": group_name,
            "image_asset_ids": [image_asset_id],
        },
        {
            "group_name": group_name,
            "photo_asset_ids": [image_asset_id],
        },
        {
            "name": group_name,
            "images": [{"asset_id": image_asset_id}],
        },
    ]

    data = request_with_variants(
        api_key,
        "POST",
        url_variants,
        payload_variants,
        expect_key="group",
    )

    possible_paths = [
        ["data", "group_id"],
        ["data", "id"],
        ["group", "id"],
        ["data", "group", "id"],
    ]

    for path in possible_paths:
        node = data
        for key in path:
            node = node.get(key) if isinstance(node, dict) else None
            if node is None:
                break
        if node:
            return node

    raise ValueError(f"Could not extract group_id from response: {json.dumps(data)}")


def train_photo_avatar_group(api_key: str, group_id: str) -> Optional[str]:
    """
    Запускает обучение группы. Возвращает job_id или None.
    """
    url_variants = [
        f"{BASE_API}/v2/photo_avatar/group/{group_id}/train",
        f"{BASE_API}/v1/photo_avatar/group/{group_id}/train",
        f"{BASE_API}/v1/avatar_groups/{group_id}/train",
    ]

    payload_variants = [
        {},
        {"group_id": group_id},
    ]

    data = request_with_variants(
        api_key,
        "POST",
        url_variants,
        payload_variants,
        expect_key="status",
    )

    return (
        data.get("data", {}).get("job_id")
        or data.get("data", {}).get("id")
        or data.get("job_id")
    )


def wait_for_group_ready(
    api_key: str, group_id: str, max_wait_minutes: int = 10
) -> bool:
    """
    Поллинг статуса группы до готовности.
    """
    url_variants = [
        f"{BASE_API}/v2/photo_avatar/group/{group_id}",
        f"{BASE_API}/v1/photo_avatar/group/{group_id}",
        f"{BASE_API}/v1/avatar_groups/{group_id}",
    ]

    start = time.time()
    max_wait = max_wait_minutes * 60
    attempt = 0

    while time.time() - start < max_wait:
        attempt += 1
        for url in url_variants:
            try:
                resp = requests.get(url, headers=auth_headers(api_key))
                if resp.status_code == 200:
                    data = resp.json()
                    status = (
                        data.get("data", {}).get("status")
                        or data.get("status")
                        or data.get("data", {}).get("group", {}).get("status")
                    )
                    if status in {"ready", "completed", "success"}:
                        print(f"✅ Группа готова (status={status})")
                        return True
                    print(f"⏳ Статус группы: {status or 'unknown'} (попытка {attempt})")
                    break
            except requests.RequestException:
                continue
        time.sleep(30)

    print("⚠️  Группа не успела перейти в состояние ready")
    return False


def create_photo_avatar_look(api_key: str, group_id: str, look_name: str) -> str:
    """
    Создает новый look (talking photo) внутри группы.
    """
    url_variants = [
        f"{BASE_API}/v2/photo_avatar/group/{group_id}/look/create",
        f"{BASE_API}/v1/photo_avatar/group/{group_id}/look/create",
        f"{BASE_API}/v1/avatar_groups/{group_id}/looks",
    ]

    payload_variants = [
        {"name": look_name},
        {"look_name": look_name},
        {"name": look_name, "style": "default"},
    ]

    data = request_with_variants(
        api_key,
        "POST",
        url_variants,
        payload_variants,
        expect_key="look",
    )

    possible_paths = [
        ["data", "look_id"],
        ["data", "id"],
        ["look", "id"],
        ["data", "look", "id"],
    ]

    for path in possible_paths:
        node = data
        for key in path:
            node = node.get(key) if isinstance(node, dict) else None
            if node is None:
                break
        if node:
            return node

    raise ValueError(f"Could not extract look_id from response: {json.dumps(data)}")


def wait_for_look_ready(
    api_key: str, group_id: str, look_id: str, max_wait_minutes: int = 10
) -> bool:
    url_variants = [
        f"{BASE_API}/v2/photo_avatar/group/{group_id}/look/{look_id}",
        f"{BASE_API}/v1/photo_avatar/group/{group_id}/look/{look_id}",
        f"{BASE_API}/v1/looks/{look_id}",
    ]

    start = time.time()
    max_wait = max_wait_minutes * 60

    while time.time() - start < max_wait:
        for url in url_variants:
            try:
                resp = requests.get(url, headers=auth_headers(api_key))
                if resp.status_code == 200:
                    data = resp.json()
                    status = (
                        data.get("data", {}).get("status")
                        or data.get("status")
                        or data.get("data", {}).get("look", {}).get("status")
                    )
                    if status in {"ready", "completed", "success"}:
                        print(f"✅ Look готов (status={status})")
                        return True
                    print(f"⏳ Статус look: {status or 'unknown'}")
                    break
            except requests.RequestException:
                continue
        time.sleep(20)

    print("⚠️  Look не успел перейти в состояние ready")
    return False


def create_talking_photo(api_key: str, look_id: str) -> str:
    """
    Создает talking photo на основе look_id.
    """
    url_variants = [
        f"{BASE_API}/v2/photo_avatar/look/{look_id}/talking_photo/create",
        f"{BASE_API}/v1/photo_avatar/look/{look_id}/talking_photo/create",
        f"{BASE_API}/v1/looks/{look_id}/talking_photos",
    ]

    payload_variants = [
        {},
        {"look_id": look_id},
    ]

    data = request_with_variants(
        api_key,
        "POST",
        url_variants,
        payload_variants,
        expect_key="talking_photo",
    )

    possible_paths = [
        ["data", "talking_photo_id"],
        ["data", "id"],
        ["talking_photo", "id"],
        ["data", "talking_photo", "id"],
    ]

    for path in possible_paths:
        node = data
        for key in path:
            node = node.get(key) if isinstance(node, dict) else None
            if node is None:
                break
        if node:
            return node

    raise ValueError(
        f"Could not extract talking_photo_id from response: {json.dumps(data)}"
    )


def wait_for_talking_photo(
    api_key: str, talking_photo_id: str, max_wait_minutes: int = 10
) -> bool:
    url_variants = [
        f"{BASE_API}/v2/talking_photo/{talking_photo_id}",
        f"{BASE_API}/v1/talking_photo/{talking_photo_id}",
    ]

    start = time.time()
    max_wait = max_wait_minutes * 60

    while time.time() - start < max_wait:
        for url in url_variants:
            try:
                resp = requests.get(url, headers=auth_headers(api_key))
                if resp.status_code == 200:
                    data = resp.json()
                    status = (
                        data.get("data", {}).get("status")
                        or data.get("status")
                        or data.get("data", {}).get("talking_photo", {}).get("status")
                    )
                    if status in {"ready", "completed", "success"}:
                        print(f"✅ Talking photo готов (status={status})")
                        return True
                    print(f"⏳ Статус talking photo: {status or 'unknown'}")
                    break
            except requests.RequestException:
                continue
        time.sleep(15)

    print("⚠️  Talking photo не готов в отведенное время")
    return False


def generate_video_with_talking_photo(
    api_key: str, talking_photo_id: str, audio_asset_id: str
) -> Optional[str]:
    """
    Генерация видео через v2/video/generate с talking_photo_id.
    """
    url = f"{BASE_API}/v2/video/generate"
    headers = auth_headers(api_key)

    payload = {
        "video_inputs": [
            {
                "character": {
                    "type": "talking_photo",
                    "talking_photo": {
                        "talking_photo_id": talking_photo_id
                    },
                },
                "voice": {
                    "type": "audio",
                    "audio_asset_id": audio_asset_id,
                },
                "background": {
                    "type": "color",
                    "value": "#000000",
                },
            }
        ],
        "test": False,
        "dimension": {"width": 720, "height": 1280},
        "video_type": "vertical",
    }

    resp = requests.post(url, headers=headers, json=payload)
    if resp.status_code == 200:
        data = resp.json()
        video_id = data.get("data", {}).get("video_id")
        if video_id:
            print(f"✅ Видео запускается! Video ID: {video_id}")
            return video_id
    else:
        print(f"❌ Ошибка генерации видео: {resp.status_code}")
        print(resp.text[:500])
    return None


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Создание видео с Photo Avatar через HeyGen API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры:

1. Полный workflow (фото + текст):
   python create_photo_avatar_video.py --photo photos/person.jpg --text "Привет!"

2. С готовым аудио:
   python create_photo_avatar_video.py --photo photos/person.jpg --audio audio.mp3

3. С кастомным именем:
   python create_photo_avatar_video.py --photo photos/person.jpg --text "Hi" --name "Anna"
        """,
    )

    parser.add_argument("--photo", required=True, help="Путь к фотографии")
    parser.add_argument("--audio", help="Путь к готовому аудио файлу")
    parser.add_argument("--text", help="Текст для генерации озвучки через ElevenLabs")
    parser.add_argument("--name", help="Имя для avatar group / look", default=None)
    parser.add_argument(
        "--wait-timeout",
        type=int,
        default=20,
        help="Минут ожидания готовности видео",
    )
    parser.add_argument(
        "--skip-video",
        action="store_true",
        help="Запустить workflow без генерации видео (только до talking_photo)",
    )

    return parser.parse_args()


def ensure_env():
    env_path = ROOT_DIR / "config" / ".env"
    load_dotenv(env_path)

    heygen_api_key = os.environ.get("HEYGEN_API_KEY")
    eleven_api_key = os.environ.get("ELEVENLABS_API_KEY")
    eleven_voice_id = os.environ.get("ELEVENLABS_VOICE_ID")

    if not heygen_api_key:
        raise RuntimeError("HEYGEN_API_KEY не найден в config/.env")

    return heygen_api_key, eleven_api_key, eleven_voice_id


def main():
    args = parse_arguments()
    heygen_api_key, eleven_api_key, eleven_voice_id = ensure_env()

    photo_path = Path(args.photo).expanduser().resolve()
    if not photo_path.exists():
        print(f"❌ Фото не найдено: {photo_path}")
        return

    name = args.name or photo_path.stem
    print("=" * 70)
    print("PHOTO AVATAR WORKFLOW")
    print("=" * 70)
    print(f"Фото: {photo_path}")
    print(f"Имя: {name}")
    print()

    # 1. Upload photo
    print("📤 Шаг 1: Загрузка фотографии...")
    image_asset = upload_asset(photo_path, heygen_api_key)
    image_asset_id = image_asset["asset_id"]
    print(f"✅ Image Asset ID: {image_asset_id}")
    print()

    # 2. Create group
    print("👥 Шаг 2: Создание группы photo avatar...")
    try:
        group_id = create_photo_avatar_group(heygen_api_key, image_asset_id, name)
    except Exception as exc:
        print("❌ Не удалось создать группу photo avatar")
        print(exc)
        return
    print(f"✅ Group ID: {group_id}")
    print()

    # 3. Train group
    print("⚙️  Шаг 3: Запуск обучения группы (может занять время)...")
    try:
        train_photo_avatar_group(heygen_api_key, group_id)
    except Exception as exc:
        print("❌ Не удалось запустить обучение группы")
        print(exc)
        return

    if not wait_for_group_ready(heygen_api_key, group_id, max_wait_minutes=20):
        print("❌ Группа не готова, прерываю workflow")
        return
    print()

    # 4. Create look
    print("✨ Шаг 4: Создание look (talking photo)...")
    try:
        look_id = create_photo_avatar_look(heygen_api_key, group_id, f"{name}_look")
    except Exception as exc:
        print("❌ Не удалось создать look")
        print(exc)
        return
    print(f"✅ Look ID: {look_id}")

    if not wait_for_look_ready(heygen_api_key, group_id, look_id, max_wait_minutes=10):
        print("❌ Look не готов, прерываю workflow")
        return
    print()

    # 5. Create talking photo
    print("🗣️  Шаг 5: Создание talking photo...")
    try:
        talking_photo_id = create_talking_photo(heygen_api_key, look_id)
    except Exception as exc:
        print("❌ Не удалось создать talking photo")
        print(exc)
        return
    print(f"✅ Talking Photo ID: {talking_photo_id}")

    if not wait_for_talking_photo(heygen_api_key, talking_photo_id, max_wait_minutes=10):
        print("❌ Talking photo не готов, прерываю workflow")
        return

    if args.skip_video:
        print("⚠️  Пропускаем генерацию видео (--skip-video)")
        return

    # 6. Prepare audio
    print("🎵 Шаг 6: Подготовка аудио...")
    audio_path = None
    if args.audio:
        audio_path = Path(args.audio).expanduser().resolve()
        if not audio_path.exists():
            print(f"❌ Аудио файл не найден: {audio_path}")
            return
    elif args.text:
        if not (eleven_api_key and eleven_voice_id):
            print("❌ Для генерации текста требуется ELEVENLABS_API_KEY и ELEVENLABS_VOICE_ID")
            return
        audio_path = Path(
            generate_audio_with_elevenlabs(
                script_text=args.text,
                output_dir=str(SCRIPT_DIR / "output"),
                audio_title=name,
                enable_audio_cutting=False,
            )
        )
    else:
        print("❌ Укажите --audio или --text")
        return

    print(f"✅ Аудио готово: {audio_path}")
    audio_asset = upload_asset(audio_path, heygen_api_key)
    audio_asset_id = audio_asset["asset_id"]
    print(f"✅ Audio Asset ID: {audio_asset_id}")
    print()

    # 7. Generate video
    print("🎬 Шаг 7: Генерация видео...")
    video_id = generate_video_with_talking_photo(
        heygen_api_key, talking_photo_id, audio_asset_id
    )
    if not video_id:
        print("❌ Не удалось запустить генерацию видео")
        return

    print("⏳ Ожидание готовности видео...")
    video_url = check_video_status(
        api_key=heygen_api_key, video_id=video_id, max_wait_minutes=args.wait_timeout
    )

    if video_url:
        print("=" * 70)
        print("✅ Видео готово!")
        print(f"Video ID: {video_id}")
        print(f"Video URL: {video_url}")
        print("=" * 70)
    else:
        print("⚠️  Видео не успело сгенерироваться. Проверьте статус позже в HeyGen.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nОстановлено пользователем.")

