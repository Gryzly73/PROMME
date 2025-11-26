from __future__ import annotations

import argparse
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

import mediapipe as mp
import numpy as np
from PIL import Image

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

TARGET_RATIO = 9 / 16


@dataclass
class CropBox:
    left: int
    top: int
    right: int
    bottom: int


def clamp(value: float, min_value: float, max_value: float) -> float:
    return max(min_value, min(max_value, value))


def detect_primary_face(
    image_np: np.ndarray,
    min_confidence: float,
    model_selection: int,
) -> mp.solutions.face_detection.FaceDetection:
    detector = mp.solutions.face_detection.FaceDetection(
        model_selection=model_selection, min_detection_confidence=min_confidence
    )
    result = detector.process(image_np)
    detector.close()

    if not result.detections:
        raise RuntimeError("Лицо не обнаружено. Попробуйте другое фото или освещение.")

    detection = max(
        result.detections,
        key=lambda det: det.location_data.relative_bounding_box.width
        * det.location_data.relative_bounding_box.height,
    )
    return detection


def build_crop_box(
    face_detection: mp.framework.formats.detection_pb2.Detection,  # type: ignore[name-defined]
    image_size: Tuple[int, int],
    face_width_multiplier: float,
    vertical_shift: float,
) -> CropBox:
    width, height = image_size
    rel_box = face_detection.location_data.relative_bounding_box

    xmin = clamp(rel_box.xmin, 0.0, 1.0)
    ymin = clamp(rel_box.ymin, 0.0, 1.0)
    rel_w = clamp(rel_box.width, 1e-4, 1.0)
    rel_h = clamp(rel_box.height, 1e-4, 1.0)

    face_cx = (xmin + rel_w / 2) * width
    face_cy = (ymin + rel_h / 2) * height

    face_width = rel_w * width
    face_width_multiplier = clamp(face_width_multiplier, 1.0, 6.0)
    crop_width = face_width * face_width_multiplier
    crop_width = clamp(crop_width, face_width, width)
    crop_height = crop_width * (16 / 9)

    if crop_height > height:
        crop_height = height
        crop_width = crop_height * (9 / 16)

    half_w = crop_width / 2
    half_h = crop_height / 2

    vertical_bias = clamp(vertical_shift, -0.4, 0.4) * crop_height
    left = face_cx - half_w
    top = face_cy - half_h - vertical_bias

    left = clamp(left, 0, width - crop_width)
    top = clamp(top, 0, height - crop_height)

    right = left + crop_width
    bottom = top + crop_height

    return CropBox(
        left=int(round(left)),
        top=int(round(top)),
        right=int(round(right)),
        bottom=int(round(bottom)),
    )


def crop_image(
    image_path: Path,
    output_path: Path,
    face_width_multiplier: float,
    vertical_shift: float,
    min_confidence: float,
    model_selection: int,
    resize_to: Optional[Tuple[int, int]],
) -> None:
    if not image_path.is_file():
        raise FileNotFoundError(f"Файл не найден: {image_path}")

    image = Image.open(image_path).convert("RGB")
    width, height = image.size
    logger.info("Исходный размер: %sx%s", width, height)

    image_np = np.array(image)
    detection = detect_primary_face(image_np, min_confidence, model_selection)
    crop_box = build_crop_box(
        detection,
        (width, height),
        face_width_multiplier,
        vertical_shift,
    )

    logger.info(
        "Выбрана область: left=%s, top=%s, right=%s, bottom=%s",
        crop_box.left,
        crop_box.top,
        crop_box.right,
        crop_box.bottom,
    )

    cropped = image.crop((crop_box.left, crop_box.top, crop_box.right, crop_box.bottom))
    if resize_to:
        cropped = cropped.resize(resize_to, Image.LANCZOS)
        logger.info("Результат дополнительно масштабирован до %sx%s", *resize_to)

    cropped.save(output_path, quality=95)
    logger.info("Готово! Файл сохранён: %s", output_path)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Обнаружить лицо с помощью MediaPipe и обрезать изображение до 9:16 "
            "вокруг главного лица."
        )
    )
    parser.add_argument("image", type=str, help="Путь к исходному изображению.")
    parser.add_argument(
        "--face-width-multiplier",
        type=float,
        default=2.5,
        help=(
            "Во сколько раз ширина кадра должна превышать ширину обнаруженного лица "
            "(1-6, по умолчанию 2.5)."
        ),
    )
    parser.add_argument(
        "--vertical-shift",
        type=float,
        default=0.1,
        help="Смещение окна вверх (положительное) или вниз в долях высоты кадра.",
    )
    parser.add_argument(
        "--min-confidence",
        type=float,
        default=0.5,
        help="Минимальная уверенность детектора лица.",
    )
    parser.add_argument(
        "--model-selection",
        type=int,
        choices=(0, 1),
        default=1,
        help="Параметр MediaPipe: 0 — близкие лица, 1 — дальние.",
    )
    parser.add_argument(
        "--resize-width",
        type=int,
        default=1080,
        help="Ширина финального изображения (по умолчанию 1080).",
    )
    parser.add_argument(
        "--resize-height",
        type=int,
        default=1920,
        help="Высота финального изображения (по умолчанию 1920).",
    )
    parser.add_argument(
        "--keep-original-size",
        action="store_true",
        help="Не масштабировать результат, сохранить оригинальный crop.",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Имя файла результата. По умолчанию добавится суффикс _facecrop рядом с исходником.",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    image_path = Path(args.image)
    output_path = (
        Path(args.output)
        if args.output
        else image_path.with_stem(f"{image_path.stem}_facecrop")
    )

    resize_to = (
        None
        if args.keep_original_size
        else (args.resize_width, args.resize_height)
    )

    crop_image(
        image_path=image_path,
        output_path=output_path,
        face_width_multiplier=args.face_width_multiplier,
        vertical_shift=args.vertical_shift,
        min_confidence=args.min_confidence,
        model_selection=args.model_selection,
        resize_to=resize_to,
    )


if __name__ == "__main__":
    main()

