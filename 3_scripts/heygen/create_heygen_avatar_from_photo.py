"""
Скрипт для создания аватара HeyGen из фотографии

Создает аватар из фотографии, получает его ID и URL,
и сохраняет информацию в таблицу.
"""
import os
import sys
import requests
import json
import csv
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime
import time

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Загружаем .env (скрипт теперь в heygen/, поэтому путь на уровень выше)
env_path = Path(__file__).parent.parent / "config" / ".env"
load_dotenv(env_path)

def create_avatar_from_photo(api_key: str, photo_path: str, avatar_name: str) -> dict:
    """
    Создает аватар в HeyGen из фотографии
    
    Returns:
        dict с информацией об аватаре: {
            "success": bool,
            "avatar_id": str,
            "avatar_name": str,
            "preview_url": str,
            "preview_image_url": str,
            "status": str,
            "error": str
        }
    """
    if not os.path.exists(photo_path):
        return {
            "success": False,
            "error": f"Файл не найден: {photo_path}"
        }
    
    # HeyGen API endpoint для создания аватара из фото
    # ВАЖНО: Этот endpoint может быть недоступен в текущей версии API
    # Пробуем разные варианты endpoint'ов
    endpoints_to_try = [
        "https://api.heygen.com/v2/avatar/create_from_photo",
        "https://api.heygen.com/v1/avatar/create_from_photo", 
        "https://api.heygen.com/v1/avatar.create_from_photo"
    ]
    
    url = endpoints_to_try[0]  # Начинаем с v2
    
    headers = {
        "X-Api-Key": api_key
    }
    
    # Определяем content type
    photo_ext = Path(photo_path).suffix.lower()
    content_type = "image/jpeg" if photo_ext in [".jpg", ".jpeg"] else "image/png"
    
    try:
        with open(photo_path, "rb") as photo_file:
            files = {
                "photo": (os.path.basename(photo_path), photo_file, content_type)
            }
            
            data = {
                "name": avatar_name
            }
            
            print(f"📤 Отправляю запрос на создание аватара '{avatar_name}'...")
            print(f"   Endpoint: {url}")
            
            # Пробуем все endpoint'ы по очереди
            response = None
            last_error = None
            
            for endpoint_url in endpoints_to_try:
                try:
                    print(f"   Пробую: {endpoint_url}...", end=" ")
                    test_response = requests.post(
                        endpoint_url,
                        headers=headers,
                        files=files,
                        data=data,
                        timeout=300
                    )
                    
                    if test_response.status_code == 200:
                        print("✅ УСПЕХ!")
                        response = test_response
                        break
                    elif test_response.status_code == 404:
                        print("❌ 404")
                        continue
                    else:
                        print(f"⚠️  {test_response.status_code}")
                        response = test_response
                        break
                except Exception as e:
                    print(f"❌ Ошибка")
                    last_error = e
                    continue
            
            if not response:
                # Если все endpoint'ы вернули 404, пробуем последний для детального анализа
                print(f"\n   ⚠️  Все endpoint'ы вернули 404")
                print(f"   Пробую последний endpoint для детального анализа...")
                response = requests.post(url, headers=headers, files=files, data=data, timeout=300)
            
            response.raise_for_status()
            
            result = response.json()
            
            # Обрабатываем разные форматы ответа
            avatar_id = None
            preview_url = None
            preview_image_url = None
            status = "unknown"
            
            if "data" in result:
                data_obj = result["data"]
                avatar_id = data_obj.get("avatar_id") or data_obj.get("id")
                preview_url = data_obj.get("preview_url") or data_obj.get("preview_video_url")
                preview_image_url = data_obj.get("preview_image_url")
                status = data_obj.get("status", "completed")
            elif "avatar_id" in result:
                avatar_id = result["avatar_id"]
                preview_url = result.get("preview_url") or result.get("preview_video_url")
                preview_image_url = result.get("preview_image_url")
                status = result.get("status", "completed")
            
            if avatar_id:
                return {
                    "success": True,
                    "avatar_id": avatar_id,
                    "avatar_name": avatar_name,
                    "preview_url": preview_url or "",
                    "preview_image_url": preview_image_url or "",
                    "status": status
                }
            else:
                return {
                    "success": False,
                    "error": f"Неожиданный формат ответа: {result}"
                }
                
    except requests.exceptions.HTTPError as http_err:
        error_detail = ""
        status_code = http_err.response.status_code if hasattr(http_err, 'response') and http_err.response else None
        
        if hasattr(http_err.response, 'text'):
            error_detail = f" - {http_err.response.text[:200]}"
        
        error_msg = f"HTTP ошибка {status_code}: {http_err}{error_detail}"
        
        # Специальная обработка для 404
        if status_code == 404:
            error_msg = "❌ ОШИБКА 404: Endpoint для создания аватара из фото недоступен"
            error_msg += "\n\n⚠️  ПРОБЛЕМА:"
            error_msg += "\n   HeyGen API не поддерживает создание аватара из фото через API."
            error_msg += "\n   Эта функция доступна только через веб-интерфейс."
            error_msg += "\n\n💡 РЕШЕНИЯ:"
            error_msg += "\n   1. Создайте аватар через веб-интерфейс:"
            error_msg += "\n      https://www.heygen.com/app/avatar"
            error_msg += "\n      Затем используйте --avatar-id с полученным ID"
            error_msg += "\n\n   2. Используйте готовые аватары:"
            error_msg += "\n      cd .. && python test_heygen_key.py"
            error_msg += "\n      Затем используйте --avatar-id с ID из списка"
            error_msg += "\n\n   3. Используйте скрипт без --photo:"
            error_msg += "\n      python create_video_with_photo_and_audio.py \\"
            error_msg += "\n          --avatar-id <существующий_id> \\"
            error_msg += "\n          --text 'Ваш текст'"
        
        return {
            "success": False,
            "error": error_msg
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Ошибка: {e}"
        }

def get_avatar_info(api_key: str, avatar_id: str) -> dict:
    """
    Получает полную информацию об аватаре по ID
    
    Returns:
        dict с информацией об аватаре
    """
    # Пробуем получить через список аватаров (более надежно)
    url = "https://api.heygen.com/v2/avatars"
    headers = {
        "X-Api-Key": api_key,
        "Accept": "application/json"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        avatars = response.json()
        if isinstance(avatars, list):
            for avatar in avatars:
                current_id = avatar.get("avatar_id") or avatar.get("id")
                if current_id == avatar_id:
                    return avatar
        
        # Если не нашли в списке, пробуем прямой запрос
        url_direct = f"https://api.heygen.com/v1/avatar.get?avatar_id={avatar_id}"
        response = requests.get(url_direct, headers=headers, timeout=30)
        if response.status_code == 200:
            result = response.json()
            if "data" in result:
                return result["data"]
            return result
        
        return {}
    except Exception as e:
        print(f"⚠️  Не удалось получить дополнительную информацию: {e}")
        return {}

def save_avatar_info(avatar_info: dict, output_dir: Path, photo_path: str):
    """Сохраняет информацию об аватаре в таблицу"""
    
    # CSV таблица
    csv_path = output_dir / "avatars.csv"
    file_exists = csv_path.exists()
    
    with open(csv_path, 'a', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        
        # Записываем заголовки, если файл новый
        if not file_exists:
            writer.writerow([
                "Дата создания", "Avatar ID", "Имя аватара", "Фото (путь)",
                "Preview URL", "Preview Image URL", "Статус"
            ])
        
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            avatar_info.get("avatar_id", ""),
            avatar_info.get("avatar_name", ""),
            str(photo_path),
            avatar_info.get("preview_url", ""),
            avatar_info.get("preview_image_url", ""),
            avatar_info.get("status", "")
        ])
    
    # JSON файл (добавляем в список)
    json_path = output_dir / "avatars.json"
    avatars_list = []
    
    if json_path.exists():
        with open(json_path, 'r', encoding='utf-8') as f:
            avatars_list = json.load(f)
    
    avatars_list.append({
        "created_at": datetime.now().isoformat(),
        **avatar_info,
        "photo_path": str(photo_path)
    })
    
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(avatars_list, f, ensure_ascii=False, indent=2)

def main():
    import argparse
    parser = argparse.ArgumentParser(
        description='Создание аватара HeyGen из фотографии',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  # Создать аватар с автоматическим именем
  python create_heygen_avatar_from_photo.py photo.jpg
  
  # Создать аватар с указанным именем
  python create_heygen_avatar_from_photo.py photo.jpg --name "Мой аватар"
  
  # Указать путь к фото в другой папке
  python create_heygen_avatar_from_photo.py photos/my_photo.jpg
        """
    )
    parser.add_argument('photo', type=str, help='Путь к фотографии (JPG, PNG)')
    parser.add_argument('--name', type=str, help='Имя аватара (по умолчанию: имя файла)')
    parser.add_argument('--output', type=str, default=None, 
                       help='Папка для сохранения (по умолчанию: текущая папка heygen)')
    args = parser.parse_args()
    
    api_key = os.environ.get("HEYGEN_API_KEY")
    if not api_key:
        print("❌ ОШИБКА: HEYGEN_API_KEY не найден в переменных окружения")
        print("   Проверьте файл config/.env")
        return
    
    # Создаем структуру папок
    # Скрипт теперь в heygen/, поэтому base_dir = текущая папка
    if args.output:
        base_dir = Path(args.output)
    else:
        base_dir = Path(__file__).parent  # Текущая папка (heygen/)
    photos_dir = base_dir / "photos"
    photos_dir.mkdir(parents=True, exist_ok=True)
    
    # Проверяем путь к фото
    photo_path = Path(args.photo)
    if not photo_path.is_absolute():
        # Если относительный путь, пробуем найти в разных местах
        if not photo_path.exists():
            # Пробуем в папке photos (относительно текущей папки скрипта)
            photo_path = photos_dir / photo_path.name
            if not photo_path.exists():
                # Пробуем в текущей директории скрипта
                photo_path = base_dir / args.photo
                if not photo_path.exists():
                    # Пробуем относительно родительской директории (3_scripts)
                    photo_path = base_dir.parent / args.photo
    
    if not photo_path.exists():
        print(f"❌ Файл не найден: {args.photo}")
        print(f"   Проверьте путь к фотографии")
        return
    
    # Определяем имя аватара
    if args.name:
        avatar_name = args.name
    else:
        avatar_name = photo_path.stem  # Имя файла без расширения
    
    print("="*70)
    print("СОЗДАНИЕ АВАТАРА HEYGEN ИЗ ФОТОГРАФИИ")
    print("="*70)
    print(f"Фотография: {photo_path}")
    print(f"Имя аватара: {avatar_name}")
    print(f"Папка для сохранения: {base_dir}")
    print()
    
    # Создаем аватар
    result = create_avatar_from_photo(api_key, str(photo_path), avatar_name)
    
    if not result["success"]:
        print(f"❌ ОШИБКА: {result.get('error', 'Неизвестная ошибка')}")
        return
    
    avatar_id = result["avatar_id"]
    print(f"✅ Аватар успешно создан!")
    print(f"   Avatar ID: {avatar_id}")
    
    # Получаем дополнительную информацию
    print("\n📥 Получаю дополнительную информацию об аватаре...")
    avatar_details = get_avatar_info(api_key, avatar_id)
    
    # Обновляем информацию с деталями
    if avatar_details:
        result["preview_url"] = avatar_details.get("preview_video_url") or avatar_details.get("preview_url") or result.get("preview_url", "")
        result["preview_image_url"] = avatar_details.get("preview_image_url") or result.get("preview_image_url", "")
        result["status"] = avatar_details.get("status", result.get("status", "completed"))
    
    # Выводим информацию
    print()
    print("="*70)
    print("ИНФОРМАЦИЯ ОБ АВАТАРЕ")
    print("="*70)
    print(f"Avatar ID: {avatar_id}")
    print(f"Имя: {avatar_name}")
    if result.get("preview_url"):
        print(f"Preview URL: {result['preview_url']}")
    if result.get("preview_image_url"):
        print(f"Preview Image URL: {result['preview_image_url']}")
    print(f"Статус: {result.get('status', 'completed')}")
    print()
    
    # Сохраняем информацию в таблицу
    print("💾 Сохраняю информацию в таблицу...")
    save_avatar_info(result, base_dir, photo_path)
    print(f"✅ Информация сохранена в {base_dir}/avatars.csv и avatars.json")
    print()
    
    print("="*70)
    print("✅ ГОТОВО!")
    print("="*70)
    print()
    print("💡 Следующие шаги:")
    print(f"   1. Добавьте в config/.env:")
    print(f"      HEYGEN_AVATAR_ID_1={avatar_id}")
    print()
    if result.get("preview_url"):
        print(f"   2. Просмотрите аватар: {result['preview_url']}")
    print()
    print(f"📁 Информация сохранена в: {base_dir}/avatars.csv")
    print("="*70)

if __name__ == "__main__":
    main()

