"""
Тест API ElevenLabs через curl-подобный запрос

Эквивалент команды:
curl -X GET "https://api.elevenlabs.io/v1/voices" \
  -H "xi-api-key: ваш_ключ" \
  -H "Accept: application/json"
"""
import os
import sys
import requests
import json
from pathlib import Path
from dotenv import load_dotenv

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Загружаем .env
env_path = Path(__file__).parent / "config" / ".env"
load_dotenv(env_path)

def test_curl_api():
    """Тестирует API через curl-подобный запрос"""
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    
    if not api_key:
        print("❌ ELEVENLABS_API_KEY не найден в переменных окружения")
        print("   Проверьте файл config/.env")
        return False
    
    print("="*70)
    print("ТЕСТ API ЧЕРЕЗ CURL-ПОДОБНЫЙ ЗАПРОС")
    print("="*70)
    print()
    print("Эквивалент команды:")
    print('curl -X GET "https://api.elevenlabs.io/v1/voices" \\')
    print(f'  -H "xi-api-key: {api_key[:20]}...{api_key[-5:]}" \\')
    print('  -H "Accept: application/json"')
    print()
    print("-"*70)
    print()
    
    # URL и заголовки (как в curl команде)
    url = "https://api.elevenlabs.io/v1/voices"
    
    # Базовые заголовки (как в curl)
    headers_basic = {
        "xi-api-key": api_key,
        "Accept": "application/json"
    }
    
    # Расширенные заголовки (имитация браузера для обхода Cloudflare)
    headers_browser = {
        "xi-api-key": api_key,
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Referer": "https://elevenlabs.io/",
        "Origin": "https://elevenlabs.io"
    }
    
    print("Вариант 1: Базовые заголовки (как в curl команде)")
    print("-"*70)
    headers = headers_basic
    
    print(f"📡 Отправка GET запроса:")
    print(f"   URL: {url}")
    print(f"   Headers:")
    print(f"     xi-api-key: {api_key[:15]}...{api_key[-5:]}")
    print(f"     Accept: application/json")
    print()
    
    try:
        response = requests.get(url, headers=headers, timeout=30, allow_redirects=True)
        
        print(f"📥 Получен ответ:")
        print(f"   Status Code: {response.status_code}")
        print(f"   Status: {response.reason}")
        print(f"   Final URL: {response.url}")
        print()
        
        # Если получили 403, пробуем с браузерными заголовками
        if response.status_code == 403 and "challenge" in response.text.lower():
            print("="*70)
            print("⚠️  Обнаружен Cloudflare Challenge")
            print("="*70)
            print("Пробую с браузерными заголовками...")
            print()
            print("Вариант 2: Браузерные заголовки (обход Cloudflare)")
            print("-"*70)
            headers = headers_browser
            response = requests.get(url, headers=headers, timeout=30, allow_redirects=True)
            print(f"📥 Получен ответ:")
            print(f"   Status Code: {response.status_code}")
            print(f"   Status: {response.reason}")
            print(f"   Final URL: {response.url}")
            print()
        
        if response.status_code == 200:
            print("="*70)
            print("✅ УСПЕХ! API работает корректно")
            print("="*70)
            print()
            
            try:
                data = response.json()
                voices = data.get("voices", [])
                print(f"📊 Получено голосов: {len(voices)}")
                print()
                
                if voices:
                    print("📋 Первые 5 голосов:")
                    print("-"*70)
                    for i, voice in enumerate(voices[:5], 1):
                        voice_id = voice.get("voice_id", "N/A")
                        name = voice.get("name", "Unknown")
                        category = voice.get("category", "")
                        print(f"{i}. {name}")
                        print(f"   ID: {voice_id}")
                        print(f"   Category: {category}")
                        print()
                    
                    if len(voices) > 5:
                        print(f"... и еще {len(voices) - 5} голосов")
                        print()
                
                # Сохраняем полный ответ в файл для анализа
                output_file = Path(__file__).parent / "test_output" / "voices_response.json"
                output_file.parent.mkdir(exist_ok=True)
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                print(f"💾 Полный ответ сохранен в: {output_file}")
                
            except json.JSONDecodeError:
                print("⚠️  Ответ не является валидным JSON")
                print(f"   Содержимое: {response.text[:200]}")
            
            return True
            
        elif response.status_code == 401:
            print("="*70)
            print("❌ ОШИБКА 401: Неавторизован")
            print("="*70)
            print("   API ключ неверный или истек срок действия")
            print(f"   Используемый ключ: {api_key}")
            print()
            print("💡 Решение: Получите новый ключ на https://elevenlabs.io/")
            return False
            
        elif response.status_code == 403:
            print("="*70)
            print("❌ ОШИБКА 403: Доступ запрещен")
            print("="*70)
            print(f"   Используемый ключ: {api_key}")
            print(f"   Длина ключа: {len(api_key)} символов")
            print()
            
            # Проверяем, не перенаправляет ли на Cloudflare
            is_cloudflare = (
                "help.elevenlabs.io" in response.url or 
                "challenge" in response.text.lower() or
                "Just a moment" in response.text or
                "cf-browser-verification" in response.text.lower()
            )
            
            if is_cloudflare:
                print("   ⚠️  Запрос заблокирован Cloudflare")
                print("   Детали:")
                print(f"   - Final URL: {response.url}")
                print(f"   - Redirected: {'Да' if response.history else 'Нет'}")
                if response.history:
                    print(f"   - Redirects: {len(response.history)}")
                    for i, hist in enumerate(response.history, 1):
                        print(f"     {i}. {hist.status_code} -> {hist.url}")
                print()
                print("   Возможные причины:")
                print("   - IP адрес заблокирован или требует верификации")
                print("   - Cloudflare требует JavaScript для проверки браузера")
                print("   - Географические ограничения")
                print("   - API ключ не имеет доступа к этому endpoint")
                print("   - Требуется верификация аккаунта на сайте")
            else:
                print("   API ключ не имеет прав для доступа")
            
            print()
            print("💡 Решения:")
            print("   1. Проверьте ключ на https://elevenlabs.io/app/settings/api-keys")
            print("   2. Убедитесь, что ключ активен")
            print("   3. Попробуйте создать новый API ключ")
            print("   4. Проверьте, не заблокирован ли ваш IP")
            
            # Показываем начало ответа для диагностики
            if response.text:
                print()
                print("📄 Анализ ответа сервера:")
                print("-"*70)
                print(f"   Длина ответа: {len(response.text)} символов")
                print(f"   Content-Type: {response.headers.get('Content-Type', 'N/A')}")
                print()
                
                # Проверяем, это HTML (Cloudflare) или JSON
                if response.text.strip().startswith('<!DOCTYPE') or response.text.strip().startswith('<html'):
                    print("   ⚠️  Ответ - HTML страница (вероятно Cloudflare challenge)")
                    if "Just a moment" in response.text:
                        print("   ⚠️  Обнаружен Cloudflare challenge page")
                    print()
                    print("   Начало HTML:")
                    print("   " + response.text[:300].replace('\n', ' '))
                elif response.text.strip().startswith('{'):
                    print("   ✅ Ответ - JSON (попробуйте распарсить)")
                    try:
                        import json
                        data = json.loads(response.text)
                        print(f"   JSON ключи: {list(data.keys())}")
                    except:
                        pass
                else:
                    print("   Начало ответа:")
                    print("   " + response.text[:300])
                print("-"*70)
            
            return False
            
        elif response.status_code == 429:
            print("="*70)
            print("⚠️  ОШИБКА 429: Превышен лимит запросов")
            print("="*70)
            print("   Подождите несколько минут и попробуйте снова")
            return False
            
        else:
            print("="*70)
            print(f"❌ ОШИБКА {response.status_code}: {response.reason}")
            print("="*70)
            print(f"   Ответ: {response.text[:500]}")
            return False
            
    except requests.exceptions.Timeout:
        print("="*70)
        print("❌ ТАЙМАУТ: Запрос занял слишком много времени")
        print("="*70)
        print("   Проверьте интернет-соединение")
        return False
        
    except requests.exceptions.ConnectionError as e:
        print("="*70)
        print("❌ ОШИБКА ПОДКЛЮЧЕНИЯ")
        print("="*70)
        print(f"   {e}")
        print("   Проверьте интернет-соединение")
        return False
        
    except Exception as e:
        print("="*70)
        print(f"❌ НЕОЖИДАННАЯ ОШИБКА: {e}")
        print("="*70)
        return False

if __name__ == "__main__":
    print()
    success = test_curl_api()
    print()
    
    if success:
        print("="*70)
        print("✅ ТЕСТ ПРОЙДЕН УСПЕШНО")
        print("="*70)
    else:
        print("="*70)
        print("❌ ТЕСТ НЕ ПРОЙДЕН")
        print("="*70)
        print()
        print("Для сравнения, попробуйте выполнить curl команду вручную:")
        print()
        api_key = os.environ.get("ELEVENLABS_API_KEY", "ваш_ключ")
        print(f'curl -X GET "https://api.elevenlabs.io/v1/voices" \\')
        print(f'  -H "xi-api-key: {api_key}" \\')
        print('  -H "Accept: application/json"')

