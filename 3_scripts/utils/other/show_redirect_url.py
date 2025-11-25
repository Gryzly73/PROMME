"""
Показывает URL редиректа и открывает статью об ограничениях

Этот скрипт делает запрос к API и показывает, куда происходит редирект,
а затем предлагает открыть статью об ограничениях в браузере.
"""
import os
import sys
import requests
import webbrowser
from pathlib import Path
from dotenv import load_dotenv

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Загружаем .env
env_path = Path(__file__).parent.parent.parent / "config" / ".env"
load_dotenv(env_path)

def show_redirect_chain():
    """Показывает цепочку редиректов"""
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        print("❌ ELEVENLABS_API_KEY не найден")
        return None
    
    print("="*70)
    print("АНАЛИЗ РЕДИРЕКТОВ API ELEVENLABS")
    print("="*70)
    print()
    print(f"API Key: {api_key[:20]}...{api_key[-5:]}")
    print()
    
    url = "https://api.elevenlabs.io/v1/voices"
    headers = {
        "xi-api-key": api_key,
        "Accept": "application/json"
    }
    
    print("📡 Отправка запроса...")
    print(f"   Начальный URL: {url}")
    print()
    
    try:
        # Отключаем автоматические редиректы, чтобы увидеть цепочку
        response = requests.get(url, headers=headers, timeout=30, allow_redirects=False)
        
        print("📥 Первый ответ:")
        print(f"   Status Code: {response.status_code}")
        print(f"   Status: {response.reason}")
        
        # Проверяем заголовок Location
        if 'Location' in response.headers:
            redirect_url = response.headers['Location']
            print(f"   Location Header: {redirect_url}")
            print()
            
            # Теперь следуем редиректу
            print("🔄 Следую редиректу...")
            print(f"   Переход на: {redirect_url}")
            print()
            
            final_response = requests.get(redirect_url, headers=headers, timeout=30, allow_redirects=True)
            final_url = final_response.url
            
            print("📥 Финальный ответ:")
            print(f"   Status Code: {final_response.status_code}")
            print(f"   Final URL: {final_url}")
            print()
            
            return final_url
        else:
            print("   ⚠️  Заголовок Location не найден")
            return None
            
    except requests.exceptions.TooManyRedirects:
        print("❌ Слишком много редиректов")
        return None
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return None

def show_full_redirect_chain():
    """Показывает полную цепочку редиректов с allow_redirects=True"""
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        print("❌ ELEVENLABS_API_KEY не найден")
        return None
    
    url = "https://api.elevenlabs.io/v1/voices"
    headers = {
        "xi-api-key": api_key,
        "Accept": "application/json"
    }
    
    print("="*70)
    print("ПОЛНАЯ ЦЕПОЧКА РЕДИРЕКТОВ")
    print("="*70)
    print()
    
    try:
        response = requests.get(url, headers=headers, timeout=30, allow_redirects=True)
        
        print("📋 История редиректов:")
        print("-"*70)
        
        if response.history:
            print(f"0. Начальный запрос: {url}")
            for i, hist in enumerate(response.history, 1):
                print(f"{i}. {hist.status_code} {hist.reason}")
                print(f"   URL: {hist.url}")
                if 'Location' in hist.headers:
                    print(f"   → Location: {hist.headers['Location']}")
                print()
            
            print(f"{len(response.history) + 1}. Финальный ответ: {response.status_code} {response.reason}")
            print(f"   Final URL: {response.url}")
        else:
            print("Редиректов не было")
            print(f"Final URL: {response.url}")
        
        print()
        print("="*70)
        print("🎯 ФИНАЛЬНЫЙ URL РЕДИРЕКТА:")
        print("="*70)
        print(f"{response.url}")
        print("="*70)
        
        return response.url
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return None

def main():
    print()
    
    # Показываем полную цепочку редиректов
    final_url = show_full_redirect_chain()
    
    if final_url:
        print()
        print("="*70)
        print("АНАЛИЗ URL")
        print("="*70)
        print()
        
        # Анализируем URL
        if "help.elevenlabs.io" in final_url:
            print("✅ Обнаружен редирект на страницу помощи ElevenLabs")
            print()
            print("📄 Это статья о:")
            if "restrict-access" in final_url or "countries" in final_url:
                print("   🌍 Географических ограничениях доступа")
                print("   📋 Возможных ограничениях по странам")
            print()
            print(f"🔗 Полный URL статьи:")
            print(f"   {final_url}")
            print()
            
            # Предлагаем открыть в браузере
            print("="*70)
            print("ОТКРЫТЬ СТАТЬЮ В БРАУЗЕРЕ?")
            print("="*70)
            print()
            print("Эта статья может содержать информацию о:")
            print("  • Географических ограничениях")
            print("  • Ограничениях доступа к API")
            print("  • Требованиях к аккаунту")
            print()
            
            try:
                choice = input("Открыть статью в браузере? (y/n): ").strip().lower()
                if choice == 'y':
                    print()
                    print("🌐 Открываю статью в браузере...")
                    webbrowser.open(final_url)
                    print("✅ Статья должна открыться в вашем браузере")
                else:
                    print()
                    print("💡 Вы можете открыть статью вручную:")
                    print(f"   {final_url}")
            except (EOFError, KeyboardInterrupt):
                print()
                print("💡 Вы можете открыть статью вручную:")
                print(f"   {final_url}")
        else:
            print(f"📄 Финальный URL: {final_url}")
            print("   (Не похоже на страницу помощи)")
    
    print()
    print("="*70)
    print("ДОПОЛНИТЕЛЬНАЯ ИНФОРМАЦИЯ")
    print("="*70)
    print()
    print("Если редирект на help.elevenlabs.io, это может означать:")
    print("  • Географические ограничения")
    print("  • Требуется верификация аккаунта")
    print("  • IP адрес заблокирован")
    print("  • API ключ не имеет доступа")
    print()
    print("Рекомендации:")
    print("  1. Прочитайте статью по ссылке выше")
    print("  2. Проверьте API ключ на https://elevenlabs.io/app/settings/api-keys")
    print("  3. Убедитесь, что аккаунт верифицирован")
    print("  4. Свяжитесь с поддержкой ElevenLabs, если проблема сохраняется")

if __name__ == "__main__":
    main()

