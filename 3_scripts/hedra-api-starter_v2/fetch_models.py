from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

MODELS_ENDPOINT = "https://api.hedra.com/web-app/public/models"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Скачать список моделей Hedra (web-app/public/models) и сохранить в JSON."
    )
    parser.add_argument(
        "--output",
        type=str,
        default=str(Path(__file__).with_name("hedra_models.json")),
        help="Путь для сохранения JSON-файла.",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Сохранять с отступами для удобства чтения.",
    )
    return parser.parse_args()


def main() -> None:
    load_dotenv()
    api_key = os.getenv("HEDRA_API_KEY")
    if not api_key:
        raise SystemExit("HEDRA_API_KEY не найден. Добавьте его в .env или переменные окружения.")

    args = parse_args()
    response = requests.get(MODELS_ENDPOINT, headers={"X-API-Key": api_key})
    if not response.ok:
        raise SystemExit(f"Hedra API вернул {response.status_code}: {response.text}")

    data = response.json()
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    json_kwargs = {"ensure_ascii": False}
    if args.pretty:
        json_kwargs["indent"] = 2

    output_path.write_text(json.dumps(data, **json_kwargs), encoding="utf-8")
    print(f"Список моделей сохранён в {output_path.resolve()}")


if __name__ == "__main__":
    main()

