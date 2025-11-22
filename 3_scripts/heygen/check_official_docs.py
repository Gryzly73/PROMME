"""
Проверка официальной документации HeyGen API
"""
import requests
import sys

# Устанавливаем UTF-8 для Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

print("="*70)
print("ПРОВЕРКА ОФИЦИАЛЬНОЙ ДОКУМЕНТАЦИИ HEYGEN")
print("="*70)
print()

# Проверяем доступность документации
docs_urls = [
    "https://docs.heygen.com",
    "https://docs.heygen.com/api",
    "https://www.heygen.com/api",
    "https://api.heygen.com/docs",
]

print("📚 Проверка доступности документации:")
print("-"*70)
for url in docs_urls:
    print(f"{url}...", end=" ")
    try:
        r = requests.get(url, timeout=5, allow_redirects=True)
        if r.status_code == 200:
            print(f"✅ {r.status_code}")
            # Проверяем, есть ли информация об аватарах
            content = r.text.lower()
            if "avatar" in content or "create" in content:
                print(f"   Содержит упоминания об аватарах/создании")
        else:
            print(f"⚠️  {r.status_code}")
    except Exception as e:
        print(f"❌ {str(e)[:30]}")

print()
print("="*70)
print("ПРОВЕРКА ENDPOINT'ОВ ЧЕРЕЗ OPTIONS/HEAD")
print("="*70)
print()

# Проверяем endpoint'ы через OPTIONS запрос (может показать доступные методы)
endpoints_to_check = [
    "https://api.heygen.com/v1/avatar.create",
    "https://api.heygen.com/v1/avatar.create_from_photo",
    "https://api.heygen.com/v2/avatar/create_from_photo",
]

for url in endpoints_to_check:
    print(f"{url}:")
    
    # OPTIONS запрос
    try:
        r = requests.options(url, timeout=5)
        print(f"   OPTIONS: {r.status_code}")
        if "Allow" in r.headers:
            print(f"   Доступные методы: {r.headers['Allow']}")
    except:
        print("   OPTIONS: ошибка")
    
    # HEAD запрос
    try:
        r = requests.head(url, timeout=5)
        print(f"   HEAD: {r.status_code}")
    except:
        print("   HEAD: ошибка")
    
    print()

print("="*70)
print("ВЫВОДЫ:")
print("="*70)
print()
print("Если документация недоступна или не содержит информации:")
print("   → Создание аватара из фото через API может быть недоступно")
print("   → Нужно обратиться в поддержку HeyGen")
print()
print("Если OPTIONS/HEAD возвращают 404:")
print("   → Endpoint точно не существует")
print("="*70)

