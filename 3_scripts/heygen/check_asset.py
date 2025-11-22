"""
Скрипт для проверки наличия asset в HeyGen по ID.

Использование:
    python check_asset.py <asset_id>
    
Или проверить из файла:
    python check_asset.py
    (автоматически загрузит image_asset_id из image_asset_id.txt)
"""

import requests
import sys
import os

API_KEY = "NzYzODNmNTI5ODYyNGMyYTg1NzFhNTNmOWY4M2Q4OTYtMTc0MDczMjczOQ=="
BASE = "https://api.heygen.com"
UPLOAD_BASE = "https://upload.heygen.com"


def check_asset(asset_id: str) -> dict:
    """Check if asset exists in HeyGen."""
    headers = {
        "X-Api-Key": API_KEY
    }
    
    results = {
        "exists": False,
        "type": None,
        "url": None,
        "details": None,
        "error": None
    }
    
    # Try different endpoints to check asset
    endpoints_to_try = [
        # Direct asset check
        f"{UPLOAD_BASE}/v1/asset/{asset_id}",
        f"{BASE}/v1/asset/{asset_id}",
        f"{BASE}/v2/asset/{asset_id}",
        # Asset info
        f"{BASE}/v1/asset.get?asset_id={asset_id}",
        f"{BASE}/v2/asset.get?asset_id={asset_id}",
        # Asset list with filter
        f"{BASE}/v1/assets?asset_id={asset_id}",
        f"{BASE}/v2/assets?asset_id={asset_id}",
    ]
    
    print(f"🔍 Проверяем asset_id: {asset_id}")
    print("-" * 70)
    
    for endpoint in endpoints_to_try:
        try:
            print(f"   Пробуем: {endpoint}...", end=" ")
            resp = requests.get(endpoint, headers=headers, timeout=10)
            
            if resp.status_code == 200:
                result = resp.json()
                print("✅ Найден!")
                
                # Try to extract info
                data = result.get("data", result)
                
                results["exists"] = True
                results["type"] = data.get("file_type") or data.get("type")
                results["url"] = data.get("url") or data.get("asset_url")
                results["details"] = data
                
                return results
            elif resp.status_code == 404:
                print("❌ 404 (Not Found)")
            else:
                print(f"⚠️  {resp.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Ошибка: {str(e)[:50]}")
            continue
        except Exception as e:
            print(f"❌ Ошибка: {str(e)[:50]}")
            continue
    
    # If not found via GET, try to use it in a request to see error
    print("\n🔍 Пробуем использовать asset в запросе для проверки...")
    test_url = f"{BASE}/v2/video/generate"
    
    # Test 1: Check as talking_photo_id
    print("   Тест 1: Проверяем как talking_photo_id...", end=" ")
    test_payload = {
        "video_inputs": [{
            "character": {
                "type": "talking_photo",
                "talking_photo_id": asset_id
            },
            "voice": {
                "type": "audio",
                "audio_asset_id": "test_audio_id"  # Fake audio for test
            }
        }],
        "test": True
    }
    
    try:
        resp = requests.post(
            test_url,
            headers={"X-Api-Key": API_KEY, "Content-Type": "application/json"},
            json=test_payload,
            timeout=10
        )
        
        resp_text = resp.text.lower()
        if "photar_not_found" in resp.text or "talking photo" in resp_text and "not found" in resp_text:
            print("❌ talking_photo не найден")
            results["talking_photo_exists"] = False
        elif "invalid" in resp_text and "audio" in resp_text:
            print("⚠️  talking_photo возможно существует (ошибка только в аудио)")
            results["talking_photo_exists"] = "maybe"
        else:
            print(f"⚠️  Неопределенный статус (HTTP {resp.status_code})")
            results["talking_photo_exists"] = "unknown"
            
    except Exception as e:
        print(f"❌ Ошибка: {str(e)[:50]}")
        results["talking_photo_exists"] = "error"
    
    # Test 2: Check as image_asset_id (if it's an image)
    print("   Тест 2: Проверяем как image_asset_id...", end=" ")
    test_payload2 = {
        "video_inputs": [{
            "character": {
                "type": "talking_photo",
                "image_asset_id": asset_id
            },
            "voice": {
                "type": "audio",
                "audio_asset_id": "test_audio_id"
            }
        }],
        "test": True
    }
    
    try:
        resp = requests.post(
            test_url,
            headers={"X-Api-Key": API_KEY, "Content-Type": "application/json"},
            json=test_payload2,
            timeout=10
        )
        
        resp_text = resp.text.lower()
        if "required" in resp_text or "invalid" in resp_text:
            print("⚠️  Формат неправильный, но asset может существовать")
            results["image_asset_exists"] = "maybe"
        else:
            print(f"⚠️  HTTP {resp.status_code}")
            results["image_asset_exists"] = "unknown"
            
    except Exception as e:
        print(f"❌ Ошибка: {str(e)[:50]}")
        results["image_asset_exists"] = "error"
    
    return results


def main():
    asset_id = None
    
    # Try to get asset_id from command line or file
    if len(sys.argv) > 1:
        asset_id = sys.argv[1]
    else:
        # Try to load from file
        try:
            with open("image_asset_id.txt", "r") as f:
                asset_id = f.read().strip()
                print(f"📂 Загружен asset_id из файла: {asset_id}\n")
        except FileNotFoundError:
            print("❌ Ошибка: Укажите asset_id или создайте файл image_asset_id.txt")
            print("\nИспользование:")
            print("  python check_asset.py <asset_id>")
            print("  python check_asset.py  # (загрузит из image_asset_id.txt)")
            sys.exit(1)
    
    if not asset_id:
        print("❌ Ошибка: asset_id не указан")
        sys.exit(1)
    
    print("=" * 70)
    print("ПРОВЕРКА ASSET В HEYGEN")
    print("=" * 70)
    print()
    
    result = check_asset(asset_id)
    
    print()
    print("=" * 70)
    print("РЕЗУЛЬТАТ ПРОВЕРКИ")
    print("=" * 70)
    print()
    
    if result["exists"] is True:
        print("✅ Asset СУЩЕСТВУЕТ в HeyGen")
        print()
        if result["type"]:
            print(f"📋 Тип: {result['type']}")
        if result["url"]:
            print(f"🔗 URL: {result['url']}")
        if result["details"]:
            print(f"\n📊 Детали:")
            print(f"   {json.dumps(result['details'], indent=2, ensure_ascii=False)}")
    elif result["exists"] is False:
        print("❌ Asset НЕ НАЙДЕН через GET запросы")
        print("   (Это не означает, что asset не существует - возможно, нет публичного API)")
    else:
        print("⚠️  Статус неопределенный через GET запросы")
    
    # Show talking photo check results
    if "talking_photo_exists" in result:
        print()
        print("📸 Проверка как talking_photo:")
        if result["talking_photo_exists"] is False:
            print("   ❌ talking_photo НЕ создан из этого image_asset_id")
            print("   💡 Нужно создать talking photo через веб-интерфейс HeyGen")
        elif result["talking_photo_exists"] == "maybe":
            print("   ⚠️  talking_photo возможно существует (требуется дополнительная проверка)")
        else:
            print(f"   ⚠️  Статус: {result['talking_photo_exists']}")
    
    if result["error"]:
        print(f"\n💡 {result['error']}")
    
    print()
    print("=" * 70)


if __name__ == "__main__":
    import json
    main()

