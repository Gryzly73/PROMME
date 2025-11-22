"""
Скрипт для создания talking photo из image_asset_id в HeyGen.

Использование:
    python create_talking_photo.py <image_asset_id>
    
Или из файла:
    python create_talking_photo.py
    (загрузит image_asset_id из image_asset_id.txt)
"""

import requests
import json
import sys
import time
import os

API_KEY = "NzYzODNmNTI5ODYyNGMyYTg1NzFhNTNmOWY4M2Q4OTYtMTc0MDczMjczOQ=="
BASE = "https://api.heygen.com"
UPLOAD_BASE = "https://upload.heygen.com"


def create_talking_photo_from_asset(image_asset_id: str) -> dict:
    """Create a talking photo from an image asset ID."""
    headers = {
        "X-Api-Key": API_KEY,
        "Content-Type": "application/json"
    }
    
    result = {
        "success": False,
        "talking_photo_id": None,
        "error": None,
        "tried_endpoints": []
    }
    
    # Расширенный список endpoints для создания talking photo
    endpoints_to_try = [
        # Avatar IV endpoints (согласно документации)
        f"{BASE}/v1/avatar_iv/create",
        f"{BASE}/v2/avatar_iv/create",
        f"{BASE}/v1/avatar_iv",
        f"{BASE}/v2/avatar_iv",
        
        # Talking photo endpoints
        f"{BASE}/v1/talking_photo/create",
        f"{BASE}/v2/talking_photo/create",
        f"{BASE}/v1/talking_photo",
        f"{BASE}/v2/talking_photo",
        
        # Photo avatar endpoints
        f"{BASE}/v1/photo_avatar/create",
        f"{BASE}/v2/photo_avatar/create",
        f"{BASE}/v1/photo_avatar",
        f"{BASE}/v2/photo_avatar",
        
        # Avatar create from photo
        f"{BASE}/v1/avatar/create_from_photo",
        f"{BASE}/v2/avatar/create_from_photo",
        f"{BASE}/v1/avatar.create_from_photo",
        f"{BASE}/v2/avatar.create_from_photo",
        
        # Upload base endpoints
        f"{UPLOAD_BASE}/v1/talking_photo/create",
        f"{UPLOAD_BASE}/v2/talking_photo/create",
    ]
    
    # Различные варианты payload
    payloads_to_try = [
        # Вариант 1: image_asset_id
        {"image_asset_id": image_asset_id},
        {"photo_asset_id": image_asset_id},
        {"asset_id": image_asset_id},
        {"image_id": image_asset_id},
        {"photo_id": image_asset_id},
        
        # Вариант 2: с дополнительными параметрами
        {
            "image_asset_id": image_asset_id,
            "name": "Talking Photo",
            "gender": "neutral"
        },
        {
            "photo_asset_id": image_asset_id,
            "name": "Talking Photo"
        },
        
        # Вариант 3: вложенная структура
        {
            "image": {
                "asset_id": image_asset_id
            }
        },
        {
            "photo": {
                "asset_id": image_asset_id
            }
        },
        
        # Вариант 4: Avatar IV формат
        {
            "image_asset_id": image_asset_id,
            "type": "talking_photo"
        },
    ]
    
    print(f"🔧 Создание talking photo из image_asset_id: {image_asset_id}")
    print("=" * 70)
    print()
    
    total_attempts = 0
    for endpoint in endpoints_to_try:
        for payload in payloads_to_try:
            total_attempts += 1
            result["tried_endpoints"].append({
                "endpoint": endpoint,
                "payload": payload,
                "status": None,
                "response": None
            })
            
            try:
                print(f"🔍 Попытка {total_attempts}: {endpoint.split('/')[-1]}")
                print(f"   Payload: {json.dumps(payload, ensure_ascii=False)}")
                
                # Пробуем POST с JSON
                resp = requests.post(endpoint, headers=headers, json=payload, timeout=15)
                
                # Если 405, пробуем другие методы
                if resp.status_code == 405:
                    # Пробуем PUT
                    try:
                        resp = requests.put(endpoint, headers=headers, json=payload, timeout=15)
                        if resp.status_code != 405:
                            print(f"   ✅ PUT сработал! Status: {resp.status_code}")
                    except:
                        pass
                    
                    # Если все еще 405, пробуем PATCH
                    if resp.status_code == 405:
                        try:
                            resp = requests.patch(endpoint, headers=headers, json=payload, timeout=15)
                            if resp.status_code != 405:
                                print(f"   ✅ PATCH сработал! Status: {resp.status_code}")
                        except:
                            pass
                    
                    # Если все еще 405, пробуем multipart/form-data
                    if resp.status_code == 405:
                        try:
                            # Конвертируем JSON payload в form data
                            form_data = {}
                            for key, value in payload.items():
                                if isinstance(value, dict):
                                    # Вложенные объекты конвертируем в JSON строки
                                    form_data[key] = json.dumps(value)
                                else:
                                    form_data[key] = str(value)
                            
                            form_headers = {"X-Api-Key": API_KEY}
                            resp = requests.post(endpoint, headers=form_headers, data=form_data, timeout=15)
                            if resp.status_code != 405:
                                print(f"   ✅ POST (form-data) сработал! Status: {resp.status_code}")
                        except:
                            pass
                
                status = resp.status_code
                resp_text = resp.text[:200]  # Первые 200 символов
                
                result["tried_endpoints"][-1]["status"] = status
                result["tried_endpoints"][-1]["response"] = resp_text
                
                print(f"   Status: {status}")
                
                if status == 200:
                    try:
                        result_data = resp.json()
                        print(f"   Response: {json.dumps(result_data, indent=2, ensure_ascii=False)[:300]}...")
                        
                        # Пытаемся извлечь talking_photo_id
                        talking_photo_id = (
                            result_data.get("data", {}).get("talking_photo_id") or
                            result_data.get("data", {}).get("id") or
                            result_data.get("data", {}).get("avatar_id") or
                            result_data.get("talking_photo_id") or
                            result_data.get("id") or
                            result_data.get("avatar_id")
                        )
                        
                        if talking_photo_id:
                            print(f"\n✅ УСПЕХ! Talking photo создан!")
                            print(f"🟦 talking_photo_id = {talking_photo_id}")
                            
                            result["success"] = True
                            result["talking_photo_id"] = talking_photo_id
                            return result
                        else:
                            print(f"   ⚠️  Успешный ответ, но talking_photo_id не найден в ответе")
                    except json.JSONDecodeError:
                        print(f"   ⚠️  Ответ не JSON: {resp_text}")
                
                elif status == 201:
                    print(f"   ✅ Created (201)")
                    try:
                        result_data = resp.json()
                        talking_photo_id = (
                            result_data.get("data", {}).get("talking_photo_id") or
                            result_data.get("data", {}).get("id") or
                            result_data.get("talking_photo_id") or
                            result_data.get("id")
                        )
                        if talking_photo_id:
                            result["success"] = True
                            result["talking_photo_id"] = talking_photo_id
                            return result
                    except:
                        pass
                
                elif status == 400:
                    error_msg = resp_text[:100]
                    print(f"   ❌ Bad Request: {error_msg}")
                    if "required" not in error_msg.lower() and "invalid" not in error_msg.lower():
                        # Может быть полезная информация
                        result["error"] = f"400: {error_msg}"
                
                elif status == 404:
                    print(f"   ❌ Not Found (404)")
                
                elif status == 405:
                    print(f"   ⚠️  Method Not Allowed (405) - endpoint существует, но метод не поддерживается")
                    # Уже пробовали другие методы выше
                
                elif status == 403:
                    print(f"   ❌ Forbidden (403) - возможно нет доступа")
                
                elif status == 401:
                    print(f"   ❌ Unauthorized (401) - проверьте API ключ")
                
                else:
                    print(f"   ⚠️  HTTP {status}: {resp_text[:100]}")
                
            except requests.exceptions.Timeout:
                print(f"   ⏱️  Timeout")
            except requests.exceptions.RequestException as e:
                print(f"   ❌ Ошибка запроса: {str(e)[:50]}")
            except Exception as e:
                print(f"   ❌ Ошибка: {str(e)[:50]}")
            
            print()
            
            # Небольшая задержка между попытками
            if total_attempts < len(endpoints_to_try) * len(payloads_to_try):
                time.sleep(0.5)
    
    result["error"] = "Не удалось создать talking photo ни через один из endpoints"
    return result


def main():
    image_asset_id = None
    
    # Получаем image_asset_id из аргументов или файла
    if len(sys.argv) > 1:
        image_asset_id = sys.argv[1]
    else:
        try:
            with open("image_asset_id.txt", "r") as f:
                image_asset_id = f.read().strip()
                print(f"📂 Загружен image_asset_id из файла: {image_asset_id}\n")
        except FileNotFoundError:
            print("❌ Ошибка: Укажите image_asset_id или создайте файл image_asset_id.txt")
            print("\nИспользование:")
            print("  python create_talking_photo.py <image_asset_id>")
            print("  python create_talking_photo.py  # (загрузит из image_asset_id.txt)")
            sys.exit(1)
    
    if not image_asset_id:
        print("❌ Ошибка: image_asset_id не указан")
        sys.exit(1)
    
    print("=" * 70)
    print("СОЗДАНИЕ TALKING PHOTO ИЗ IMAGE_ASSET_ID")
    print("=" * 70)
    print()
    
    result = create_talking_photo_from_asset(image_asset_id)
    
    print()
    print("=" * 70)
    print("РЕЗУЛЬТАТ")
    print("=" * 70)
    print()
    
    if result["success"]:
        talking_photo_id = result["talking_photo_id"]
        print(f"✅ УСПЕХ! Talking photo создан!")
        print(f"🟦 talking_photo_id = {talking_photo_id}")
        
        # Сохраняем talking_photo_id в файл
        try:
            with open("talking_photo_id.txt", "w") as f:
                f.write(talking_photo_id)
            print(f"\n💾 talking_photo_id сохранен в talking_photo_id.txt")
            print(f"   Теперь можно использовать его в generate_video.py")
        except Exception as e:
            print(f"\n⚠️  Не удалось сохранить talking_photo_id: {e}")
            print(f"   Сохраните вручную: {talking_photo_id}")
    else:
        print("❌ НЕ УДАЛОСЬ создать talking photo")
        print()
        print("💡 Возможные причины:")
        print("   1. Endpoint для создания talking photo не существует в API")
        print("   2. Нужны дополнительные параметры или права доступа")
        print("   3. Talking photo нужно создавать через веб-интерфейс")
        print()
        print("💡 Решения:")
        print("   1. Создайте talking photo через веб-интерфейс: https://www.heygen.com/app/avatar")
        print("   2. Используйте готовый avatar_id вместо talking_photo_id")
        print("   3. Попробуйте использовать image_asset_id напрямую в generate_video.py")
        
        if result["error"]:
            print(f"\n📋 Последняя ошибка: {result['error']}")
        
        # Показываем статистику попыток
        if result["tried_endpoints"]:
            print(f"\n📊 Всего попыток: {len(result['tried_endpoints'])}")
            successful = [e for e in result["tried_endpoints"] if e["status"] in [200, 201]]
            if successful:
                print(f"   Успешных ответов: {len(successful)}")
                print(f"   Но talking_photo_id не найден в ответах")
    
    print()
    print("=" * 70)


if __name__ == "__main__":
    main()

