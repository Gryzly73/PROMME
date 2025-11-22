"""
Быстрое открытие статьи о географических ограничениях ElevenLabs
"""
import webbrowser
import sys

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

url = "https://help.elevenlabs.io/hc/en-us/articles/22497891312401-Do-you-restrict-access-to-the-service-and-platform-for-any-specific-countries-add"

print("="*70)
print("ОТКРЫТИЕ СТАТЬИ О ГЕОГРАФИЧЕСКИХ ОГРАНИЧЕНИЯХ")
print("="*70)
print()
print("🔗 URL статьи:")
print(f"   {url}")
print()
print("📄 Эта статья содержит информацию о:")
print("   • Географических ограничениях доступа к ElevenLabs")
print("   • Ограничениях по странам")
print("   • Требованиях к аккаунту")
print()
print("🌐 Открываю статью в браузере...")
print()

webbrowser.open(url)

print("✅ Статья должна открыться в вашем браузере")
print()
print("="*70)
print("ЧТО ДЕЛАТЬ ДАЛЬШЕ")
print("="*70)
print()
print("1. Прочитайте статью о географических ограничениях")
print("2. Проверьте, не находится ли ваш регион в списке ограничений")
print("3. Если да - используйте VPN или свяжитесь с поддержкой")
print("4. Проверьте API ключ на https://elevenlabs.io/app/settings/api-keys")
print()

