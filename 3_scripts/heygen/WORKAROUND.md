# Обходное решение: Создание аватара из фото

## ⚠️ Проблема

Endpoint `https://api.heygen.com/v1/avatar.create_from_photo` возвращает **404 Not Found**.

Создание аватара из фото через API **недоступно** в текущей версии HeyGen API.

## ✅ Решение: Используйте готовые аватары или создайте через веб-интерфейс

### Вариант 1: Создать аватар через веб-интерфейс (рекомендуется)

1. Перейдите на https://www.heygen.com/app/avatar
2. Войдите в свой аккаунт
3. Нажмите "Create Avatar" → "From Photo"
4. Загрузите ваше фото
5. Дождитесь создания аватара (1-3 минуты)
6. Скопируйте **Avatar ID** из интерфейса
7. Используйте его в скрипте:

```bash
cd 3_scripts/heygen
python create_video_with_photo_and_audio.py \
    --avatar-id <avatar_id_из_веб_интерфейса> \
    --text "Ваш текст для озвучки"
```

### Вариант 2: Использовать готовые аватары

```bash
# Получить список доступных аватаров
cd 3_scripts
python test_heygen_key.py

# Вы увидите список аватаров с их ID
# Используйте один из них:
cd heygen
python create_video_with_photo_and_audio.py \
    --avatar-id c796d79ed69b4c259badf4a91017b144 \
    --text "Ваш текст"
```

### Вариант 3: Сохранить Avatar ID в .env

После создания аватара через веб-интерфейс, добавьте его в `config/.env`:

```env
HEYGEN_AVATAR_ID_1=<ваш_avatar_id>
```

Тогда можно использовать без указания `--avatar-id`:

```bash
python create_video_with_photo_and_audio.py \
    --text "Ваш текст"
```

## 📝 Обновленный workflow

### Шаг 1: Создайте аватар (через веб-интерфейс)
- Перейдите на https://www.heygen.com/app/avatar
- Создайте аватар из фото
- Скопируйте Avatar ID

### Шаг 2: Создайте видео
```bash
cd 3_scripts/heygen
python create_video_with_photo_and_audio.py \
    --avatar-id <ваш_avatar_id> \
    --text "Ваш текст для озвучки"
```

Или используйте текстовый файл:
```bash
python create_video_with_photo_and_audio.py \
    --avatar-id <ваш_avatar_id> \
    --text-file ../examples/example_text_simple.txt
```

## 🔍 Проверка доступности endpoint

Если хотите проверить, когда endpoint станет доступен:

```bash
curl -X POST "https://api.heygen.com/v1/avatar.create_from_photo" \
  -H "X-Api-Key: ваш_ключ" \
  -F "photo=@test.jpg" \
  -F "name=test"
```

Если получаете 404, endpoint все еще недоступен.

## 💡 Рекомендация

**Используйте готовые аватары или создавайте через веб-интерфейс**, так как это:
- ✅ Более надежно
- ✅ Больше контроля над процессом
- ✅ Можно выбрать лучший результат
- ✅ Не зависит от изменений API

