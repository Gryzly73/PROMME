from __future__ import annotations

import argparse
import json
import logging
import os
import time
from pathlib import Path
from typing import Any, Dict, Optional

import requests
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("hedra_legacy")

BASE_URL = "https://api.hedra.com/api"


class HedraLegacyClient:
    def __init__(self, api_key: str) -> None:
        self.session = requests.Session()
        self.session.headers.update({"X-API-Key": api_key})

    def upload_portrait(self, image_path: Path, aspect_ratio: str) -> str:
        url = f"{BASE_URL}/v1/portrait"
        with image_path.open("rb") as fh:
            files = {"file": (image_path.name, fh, "image/jpeg")}
            params = {"aspect_ratio": aspect_ratio}
            response = self.session.post(url, files=files, params=params)
        response.raise_for_status()
        portrait_url = response.json()["url"]
        logger.info("Изображение загружено: %s", portrait_url)
        return portrait_url

    def upload_audio(self, audio_path: Path) -> str:
        url = f"{BASE_URL}/v1/audio"
        with audio_path.open("rb") as fh:
            files = {"file": (audio_path.name, fh, "audio/mpeg")}
            response = self.session.post(url, files=files)
        response.raise_for_status()
        audio_url = response.json()["url"]
        logger.info("Аудио загружено: %s", audio_url)
        return audio_url

    def init_character(self, payload: Dict[str, Any]) -> str:
        url = f"{BASE_URL}/v1/characters"
        response = self.session.post(url, json=payload)
        if not response.ok:
            logger.error("Hedra вернул %s: %s", response.status_code, response.text)
        response.raise_for_status()
        data = response.json()
        job_id = data.get("jobId")
        if not job_id:
            raise RuntimeError(f"Неожиданный ответ Hedra: {data}")
        logger.info("Запуск персонажа успешно создан: jobId=%s", job_id)
        return job_id

    def get_project(self, job_id: str) -> Dict[str, Any]:
        url = f"{BASE_URL}/v1/projects/{job_id}"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()


def build_payload(args: argparse.Namespace, avatar_url: str, audio_url: Optional[str]) -> Dict[str, Any]:
    audio_source = "audio" if audio_url else "tts"
    payload: Dict[str, Any] = {
        "audioSource": audio_source,
        "avatarImage": avatar_url,
        "aspectRatio": args.aspect_ratio,
    }

    if audio_source == "audio":
        payload["voiceUrl"] = audio_url
    else:
        payload["voiceId"] = args.voice_id
        payload["text"] = args.text or ""

    if args.prompt:
        payload["prompt"] = args.prompt

    if args.seed is not None:
        payload["seed"] = args.seed

    if args.avatar_prompt:
        payload["avatarImageInput"] = {"prompt": args.avatar_prompt}
        if args.avatar_seed is not None:
            payload["avatarImageInput"]["seed"] = args.avatar_seed

    if args.extra:
        try:
            extra_dict = json.loads(args.extra)
            payload.update(extra_dict)
        except json.JSONDecodeError as exc:
            raise ValueError("Не удалось распарсить JSON в --extra") from exc

    logger.debug("Payload для /v1/characters: %s", payload)
    return payload


def poll_until_complete(
    client: HedraLegacyClient,
    job_id: str,
    interval: float,
    timeout: float,
) -> Dict[str, Any]:
    start = time.time()
    while True:
        project = client.get_project(job_id)
        status = project.get("status") or project.get("state")
        logger.info("Статус проекта %s: %s", job_id, status)

        if status in {"completed", "complete", "failed", "error"}:
            return project

        if (time.time() - start) > timeout:
            raise TimeoutError("Ожидание готовности проекта превысило timeout.")

        time.sleep(interval)


def download_video(url: str, output_dir: Path, filename: Optional[str]) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    name = filename or f"{int(time.time())}.mp4"
    output_path = output_dir / name

    logger.info("Скачиваем видео: %s -> %s", url, output_path)
    with requests.get(url, stream=True) as response:
        response.raise_for_status()
        with output_path.open("wb") as file_handle:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    file_handle.write(chunk)

    logger.info("Видео сохранено в %s", output_path.resolve())
    return output_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Hedra legacy workflow: portrait upload + audio + character generation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    group_image = parser.add_mutually_exclusive_group(required=True)
    group_image.add_argument("--image", type=str, help="Путь к локальному файлу изображения.")
    group_image.add_argument("--image-url", type=str, help="URL уже загруженного изображения.")

    group_audio = parser.add_mutually_exclusive_group(required=False)
    group_audio.add_argument("--audio-file", type=str, help="Путь к локальному аудио-файлу.")
    group_audio.add_argument("--audio-url", type=str, help="URL уже загруженного аудио.")

    parser.add_argument("--aspect-ratio", choices=["1:1", "9:16", "16:9"], default="9:16", help="Соотношение сторон.")
    parser.add_argument("--text", type=str, help="Текст для TTS-генерации Hedra (используется, если нет --audio-file/--audio-url).")
    parser.add_argument("--voice-id", type=str, help="Voice ID для TTS-режима Hedra.")
    parser.add_argument("--prompt", type=str, help="Общее текстовое описание сцены/характера.")
    parser.add_argument("--seed", type=int, help="Seed генерации персонажа.")
    parser.add_argument("--avatar-prompt", type=str, help="Доп. подсказка для avatarImageInput.")
    parser.add_argument("--avatar-seed", type=int, help="Seed для avatarImageInput.")
    parser.add_argument("--extra", type=str, help="JSON-строка для добавления произвольных полей в payload /v1/characters.")

    parser.add_argument("--wait", action="store_true", help="Ждать завершения проекта и выводить финальный статус.")
    parser.add_argument("--poll-interval", type=float, default=5.0, help="Интервал между запросами статуса.")
    parser.add_argument("--timeout", type=float, default=600.0, help="Максимальное время ожидания (сек).")
    parser.add_argument("--output-dir", type=str, default=str(Path(__file__).resolve().parent / "output"), help="Папка для скачивания финального видео.")
    parser.add_argument("--output-name", type=str, help="Имя файла видео (по умолчанию jobId или timestamp).")

    return parser.parse_args()


def main() -> None:
    load_dotenv()
    args = parse_args()

    api_key = os.getenv("HEDRA_API_KEY")
    if not api_key:
        raise SystemExit("Переменная HEDRA_API_KEY не задана. Укажите её в окружении или .env")

    client = HedraLegacyClient(api_key)

    if args.image_url:
        avatar_url = args.image_url
    else:
        avatar_url = client.upload_portrait(Path(args.image), args.aspect_ratio)

    audio_url: Optional[str] = None
    if args.audio_url:
        audio_url = args.audio_url
    elif args.audio_file:
        audio_url = client.upload_audio(Path(args.audio_file))
    else:
        if not args.text or not args.voice_id:
            raise SystemExit("Для TTS-режима укажите и --text, и --voice-id.")

    payload = build_payload(args, avatar_url, audio_url)
    job_id = client.init_character(payload)
    print("=" * 60)
    print(f"Создан jobId: {job_id}")
    print("=" * 60)

    if args.wait:
        project = poll_until_complete(client, job_id, args.poll_interval, args.timeout)
        print("Финальный ответ проекта:")
        print(json.dumps(project, ensure_ascii=False, indent=2))
        download_url = project.get("downloadUrl") or project.get("videoUrl")
        if download_url:
            filename = args.output_name or f"{job_id}.mp4"
            download_video(download_url, Path(args.output_dir), filename)
        else:
            logger.info("Hedra не вернула ссылку на видео в проекте.")


if __name__ == "__main__":
    main()

