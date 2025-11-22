"""
Скрипт для загрузки изображения в HeyGen и сохранения image_asset_id.

Использование:
    python upload_photo.py photo.jpg
    
После загрузки image_asset_id будет сохранен в image_asset_id.txt
для последующего использования в generate_video.py
"""

import requests
import sys
import os

API_KEY = "NzYzODNmNTI5ODYyNGMyYTg1NzFhNTNmOWY4M2Q4OTYtMTc0MDczMjczOQ=="
BASE = "https://api.heygen.com"


def upload_asset(file_path: str, content_type: str = None) -> dict:
    """Upload an asset (audio or image) to HeyGen."""
    url = "https://upload.heygen.com/v1/asset"

    headers = {
        "X-Api-Key": API_KEY
    }
    
    # Determine content type if not provided
    if content_type is None:
        if file_path.lower().endswith(('.mp3', '.wav', '.m4a', '.ogg')):
            content_type = "audio/mpeg"
        elif file_path.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
            content_type = "image/jpeg"
        else:
            content_type = "application/octet-stream"
    
    headers["Content-Type"] = content_type

    print(f"📤 Uploading {file_path}...")
    with open(file_path, "rb") as file:
        resp = requests.post(url, headers=headers, data=file)

    print(f"📊 Upload status: {resp.status_code}")
    
    resp.raise_for_status()
    result = resp.json()
    
    if "data" in result and "id" in result["data"]:
        return {"asset_id": result["data"]["id"], "asset_url": result["data"].get("url", "")}
    else:
        raise ValueError(f"Unexpected response format: {result}")


def main():
    if len(sys.argv) < 2:
        print("❌ Ошибка: Укажите путь к изображению")
        print("\nИспользование:")
        print("  python upload_photo.py photo.jpg")
        print("\nПримеры:")
        print("  python upload_photo.py driver.jpg")
        print("  python upload_photo.py photos/my_photo.png")
        sys.exit(1)
    
    photo_path = sys.argv[1]
    
    if not os.path.exists(photo_path):
        print(f"❌ Ошибка: Файл не найден: {photo_path}")
        sys.exit(1)
    
    print("="*70)
    print("ЗАГРУЗКА ИЗОБРАЖЕНИЯ В HEYGEN")
    print("="*70)
    print()
    
    try:
        # Upload photo
        photo_asset = upload_asset(photo_path)
        image_asset_id = photo_asset["asset_id"]
        image_asset_url = photo_asset.get("asset_url", "")

        print(f"\n✅ Изображение загружено успешно!")
        print(f"🟦 image_asset_id = {image_asset_id}")
        if image_asset_url:
            print(f"🔗 URL: {image_asset_url}")
        
        # Save image_asset_id to file
        output_file = "image_asset_id.txt"
        try:
            with open(output_file, "w") as f:
                f.write(image_asset_id)
            print(f"\n💾 image_asset_id сохранен в {output_file}")
            print(f"   Теперь можно использовать generate_video.py для создания видео")
        except Exception as e:
            print(f"\n⚠️  Не удалось сохранить image_asset_id: {e}")
            print(f"   Сохраните этот ID вручную: {image_asset_id}")
        
        print("\n" + "="*70)
        print("✅ ГОТОВО! Теперь можно запустить generate_video.py")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Ошибка при загрузке: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

