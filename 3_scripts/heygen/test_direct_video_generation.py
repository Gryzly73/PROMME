"""
Тестирование прямой генерации видео из image_asset_id и audio_asset_id
без создания постоянного аватара.

Цель: найти способ генерировать видео напрямую из загруженных файлов.
"""

import requests
import json
import sys
import os

API_KEY = "NzYzODNmNTI5ODYyNGMyYTg1NzFhNTNmOWY4M2Q4OTYtMTc0MDczMjczOQ=="
BASE = "https://api.heygen.com"
UPLOAD_BASE = "https://upload.heygen.com"


def upload_asset(file_path: str, content_type: str = None) -> dict:
    """Upload an asset (audio or image) to HeyGen."""
    url = f"{UPLOAD_BASE}/v1/asset"

    headers = {
        "X-Api-Key": API_KEY
    }
    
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


def test_direct_video_generation(image_asset_id: str, audio_asset_id: str):
    """Тестирует все возможные способы генерации видео напрямую."""
    
    url = f"{BASE}/v2/video/generate"
    headers = {
        "X-Api-Key": API_KEY,
        "Content-Type": "application/json"
    }
    
    # Все возможные варианты для прямой генерации
    formats_to_try = [
        # === ГРУППА 1: Talking Photo с image_asset_id напрямую ===
        {
            "name": "talking_photo + image_asset_id (прямо)",
            "payload": {
                "video_inputs": [{
                    "character": {
                        "type": "talking_photo",
                        "image_asset_id": image_asset_id
                    },
                    "voice": {
                        "type": "audio",
                        "audio_asset_id": audio_asset_id
                    },
                    "background": {"type": "color", "value": "#000000"}
                }],
                "test": False,
                "dimension": {"width": 720, "height": 1280},
                "video_type": "vertical"
            }
        },
        {
            "name": "talking_photo + photo_asset_id",
            "payload": {
                "video_inputs": [{
                    "character": {
                        "type": "talking_photo",
                        "photo_asset_id": image_asset_id
                    },
                    "voice": {
                        "type": "audio",
                        "audio_asset_id": audio_asset_id
                    },
                    "background": {"type": "color", "value": "#000000"}
                }],
                "test": False,
                "dimension": {"width": 720, "height": 1280},
                "video_type": "vertical"
            }
        },
        {
            "name": "talking_photo + asset_id",
            "payload": {
                "video_inputs": [{
                    "character": {
                        "type": "talking_photo",
                        "asset_id": image_asset_id
                    },
                    "voice": {
                        "type": "audio",
                        "audio_asset_id": audio_asset_id
                    },
                    "background": {"type": "color", "value": "#000000"}
                }],
                "test": False,
                "dimension": {"width": 720, "height": 1280},
                "video_type": "vertical"
            }
        },
        
        # === ГРУППА 2: Talking Photo с вложенной структурой ===
        {
            "name": "talking_photo + image (вложенная структура)",
            "payload": {
                "video_inputs": [{
                    "character": {
                        "type": "talking_photo",
                        "talking_photo": {
                            "image_asset_id": image_asset_id
                        }
                    },
                    "voice": {
                        "type": "audio",
                        "audio_asset_id": audio_asset_id
                    },
                    "background": {"type": "color", "value": "#000000"}
                }],
                "test": False,
                "dimension": {"width": 720, "height": 1280},
                "video_type": "vertical"
            }
        },
        
        # === ГРУППА 3: Avatar IV формат ===
        {
            "name": "Avatar IV формат (actor)",
            "payload": {
                "actor": "avatar_v4",
                "image_asset_id": image_asset_id,
                "audio_asset_id": audio_asset_id,
                "name": "Direct Video Generation"
            }
        },
        {
            "name": "Avatar IV формат (video_inputs)",
            "payload": {
                "video_inputs": [{
                    "character": {
                        "type": "avatar_iv",
                        "image_asset_id": image_asset_id
                    },
                    "voice": {
                        "type": "audio",
                        "audio_asset_id": audio_asset_id
                    },
                    "background": {"type": "color", "value": "#000000"}
                }],
                "test": False,
                "dimension": {"width": 720, "height": 1280},
                "video_type": "vertical"
            }
        },
        
        # === ГРУППА 4: Photo avatar ===
        {
            "name": "photo_avatar + image_asset_id",
            "payload": {
                "video_inputs": [{
                    "character": {
                        "type": "photo_avatar",
                        "image_asset_id": image_asset_id
                    },
                    "voice": {
                        "type": "audio",
                        "audio_asset_id": audio_asset_id
                    },
                    "background": {"type": "color", "value": "#000000"}
                }],
                "test": False,
                "dimension": {"width": 720, "height": 1280},
                "video_type": "vertical"
            }
        },
        
        # === ГРУППА 5: Прямая ссылка на asset ===
        {
            "name": "character + image_url (из asset)",
            "payload": {
                "video_inputs": [{
                    "character": {
                        "type": "talking_photo",
                        "image_url": f"https://resource2.heygen.ai/image/{image_asset_id}/original"
                    },
                    "voice": {
                        "type": "audio",
                        "audio_asset_id": audio_asset_id
                    },
                    "background": {"type": "color", "value": "#000000"}
                }],
                "test": False,
                "dimension": {"width": 720, "height": 1280},
                "video_type": "vertical"
            }
        },
        
        # === ГРУППА 6: Упрощенный формат ===
        {
            "name": "Упрощенный формат (без video_inputs)",
            "payload": {
                "image_asset_id": image_asset_id,
                "audio_asset_id": audio_asset_id,
                "test": False
            }
        },
    ]
    
    print("=" * 70)
    print("ТЕСТИРОВАНИЕ ПРЯМОЙ ГЕНЕРАЦИИ ВИДЕО")
    print("=" * 70)
    print()
    print(f"📸 image_asset_id: {image_asset_id}")
    print(f"🎵 audio_asset_id: {audio_asset_id}")
    print()
    print("=" * 70)
    print()
    
    successful_formats = []
    failed_formats = []
    
    for i, format_info in enumerate(formats_to_try, 1):
        name = format_info["name"]
        payload = format_info["payload"]
        
        print(f"🔍 Тест {i}/{len(formats_to_try)}: {name}")
        print(f"   Payload keys: {list(payload.keys())}")
        
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=15)
            status = resp.status_code
            resp_text = resp.text[:400]
            
            print(f"   Status: {status}")
            
            if status == 200:
                try:
                    result = resp.json()
                    video_id = result.get("data", {}).get("video_id")
                    
                    if video_id:
                        print(f"\n   ✅✅✅ УСПЕХ! Видео создано!")
                        print(f"   🎬 Video ID: {video_id}")
                        print(f"   📋 Формат: {name}")
                        print(f"   📦 Payload: {json.dumps(payload, indent=2, ensure_ascii=False)}")
                        
                        successful_formats.append({
                            "name": name,
                            "payload": payload,
                            "video_id": video_id
                        })
                        
                        # Сохраняем успешный формат
                        with open("successful_video_format.json", "w", encoding="utf-8") as f:
                            json.dump({
                                "format_name": name,
                                "payload": payload,
                                "video_id": video_id,
                                "image_asset_id": image_asset_id,
                                "audio_asset_id": audio_asset_id
                            }, f, indent=2, ensure_ascii=False)
                        
                        print(f"\n   💾 Успешный формат сохранен в successful_video_format.json")
                        return successful_formats
                    else:
                        print(f"   ⚠️  200 OK, но video_id не найден")
                        print(f"   Response: {resp_text[:200]}")
                except json.JSONDecodeError:
                    print(f"   ⚠️  Ответ не JSON: {resp_text[:200]}")
            
            elif status == 400:
                error_msg = resp_text[:200]
                print(f"   ❌ 400 Bad Request")
                
                # Анализируем ошибку
                if "talking_photo_id" in error_msg.lower() and "required" in error_msg.lower():
                    print(f"      → Требуется talking_photo_id (не image_asset_id)")
                elif "invalid" in error_msg.lower():
                    print(f"      → Неверный формат параметров")
                elif "not found" in error_msg.lower():
                    print(f"      → Asset не найден")
                else:
                    print(f"      → {error_msg[:150]}")
                
                failed_formats.append({
                    "name": name,
                    "status": status,
                    "error": error_msg[:200]
                })
            
            elif status == 404:
                print(f"   ❌ 404 Not Found")
                failed_formats.append({
                    "name": name,
                    "status": status,
                    "error": "Endpoint not found"
                })
            
            else:
                print(f"   ⚠️  HTTP {status}")
                print(f"   Response: {resp_text[:200]}")
                failed_formats.append({
                    "name": name,
                    "status": status,
                    "error": resp_text[:200]
                })
        
        except Exception as e:
            print(f"   ❌ Ошибка: {str(e)[:100]}")
            failed_formats.append({
                "name": name,
                "status": "error",
                "error": str(e)
            })
        
        print()
    
    # Итоги
    print("=" * 70)
    print("ИТОГИ ТЕСТИРОВАНИЯ")
    print("=" * 70)
    print()
    
    if successful_formats:
        print(f"✅ НАЙДЕНО РЕШЕНИЕ! Успешных форматов: {len(successful_formats)}")
        for fmt in successful_formats:
            print(f"   • {fmt['name']}")
            print(f"     Video ID: {fmt['video_id']}")
    else:
        print(f"❌ РЕШЕНИЕ НЕ НАЙДЕНО")
        print()
        print("💡 Выводы:")
        print("   1. Прямая генерация видео из image_asset_id и audio_asset_id")
        print("      через API HeyGen НЕ ПОДДЕРЖИВАЕТСЯ")
        print()
        print("   2. Требуется предварительное создание talking photo или avatar")
        print()
        print("   3. Возможные решения:")
        print("      a) Создать talking photo через веб-интерфейс HeyGen")
        print("      b) Использовать готовый avatar_id")
        print("      c) Найти альтернативный сервис, который поддерживает")
        print("         прямую генерацию из фото и аудио")
        
        if failed_formats:
            print()
            print("📊 Статистика ошибок:")
            error_types = {}
            for fmt in failed_formats:
                status = fmt.get("status", "unknown")
                error_types[status] = error_types.get(status, 0) + 1
            
            for status, count in error_types.items():
                print(f"   • {status}: {count} попыток")
    
    print()
    print("=" * 70)
    
    return successful_formats if successful_formats else None


def main():
    # Загружаем IDs из файлов, аргументов или загружаем файлы
    image_asset_id = None
    audio_asset_id = None
    
    print("=" * 70)
    print("ТЕСТИРОВАНИЕ ПРЯМОЙ ГЕНЕРАЦИИ ВИДЕО")
    print("=" * 70)
    print()
    
    # Обработка аргументов
    if len(sys.argv) >= 2:
        # Если первый аргумент - путь к файлу (аудио)
        if os.path.exists(sys.argv[1]) and sys.argv[1].lower().endswith(('.mp3', '.wav', '.m4a', '.ogg')):
            audio_path = sys.argv[1]
            print(f"🎵 Найден аудио файл: {audio_path}")
            print("   Загружаем аудио...")
            try:
                audio_asset = upload_asset(audio_path)
                audio_asset_id = audio_asset["asset_id"]
                print(f"✅ Аудио загружено! audio_asset_id = {audio_asset_id}\n")
            except Exception as e:
                print(f"❌ Ошибка при загрузке аудио: {e}")
                sys.exit(1)
        else:
            # Первый аргумент - audio_asset_id
            audio_asset_id = sys.argv[1]
            print(f"🎵 Используем audio_asset_id: {audio_asset_id}\n")
        
        # Второй аргумент - image_asset_id (если есть)
        if len(sys.argv) >= 3:
            if os.path.exists(sys.argv[2]) and sys.argv[2].lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
                image_path = sys.argv[2]
                print(f"📸 Найден файл изображения: {image_path}")
                print("   Загружаем изображение...")
                try:
                    image_asset = upload_asset(image_path)
                    image_asset_id = image_asset["asset_id"]
                    print(f"✅ Изображение загружено! image_asset_id = {image_asset_id}\n")
                except Exception as e:
                    print(f"❌ Ошибка при загрузке изображения: {e}")
                    sys.exit(1)
            else:
                image_asset_id = sys.argv[2]
                print(f"📸 Используем image_asset_id: {image_asset_id}\n")
    
    # Если не указаны, пробуем загрузить из файлов
    if not image_asset_id:
        try:
            with open("image_asset_id.txt", "r") as f:
                image_asset_id = f.read().strip()
                print(f"📂 Загружен image_asset_id из файла: {image_asset_id}\n")
        except FileNotFoundError:
            print("❌ Ошибка: image_asset_id не найден")
            print("\nИспользование:")
            print("  python test_direct_video_generation.py <audio_file> [image_asset_id]")
            print("  python test_direct_video_generation.py <audio_asset_id> [image_asset_id]")
            print("  python test_direct_video_generation.py <audio_file> <image_file>")
            print("\nПримеры:")
            print("  python test_direct_video_generation.py audio.mp3")
            print("  python test_direct_video_generation.py audio.mp3 8e3aa013ad764cc489b6550fc729fb6f")
            print("  python test_direct_video_generation.py audio.mp3 photo.jpg")
            sys.exit(1)
    
    if not audio_asset_id:
        print("❌ Ошибка: audio_asset_id не указан")
        print("\nИспользование:")
        print("  python test_direct_video_generation.py <audio_file>")
        print("  python test_direct_video_generation.py <audio_asset_id>")
        sys.exit(1)
    
    if not image_asset_id:
        print("❌ Ошибка: image_asset_id не найден")
        sys.exit(1)
    
    result = test_direct_video_generation(image_asset_id, audio_asset_id)
    
    if result:
        print("\n✅ РЕШЕНИЕ НАЙДЕНО! Можно генерировать видео напрямую!")
    else:
        print("\n❌ Прямая генерация не поддерживается. Нужен talking_photo_id или avatar_id.")


if __name__ == "__main__":
    main()

