# Важное замечание о создании аватаров

## ⚠️ Проблема с API endpoint

Endpoint `https://api.heygen.com/v1/avatar.create_from_photo` возвращает **404 Not Found**.

Это означает, что создание аватара из фото через API может быть:
- Недоступно в текущей версии API
- Требует специальных прав доступа
- Доступно только через веб-интерфейс

## 💡 Решения

### Вариант 1: Создать аватар через веб-интерфейс (рекомендуется)

1. Перейдите на https://www.heygen.com/app/avatar
2. Войдите в свой аккаунт
3. Создайте аватар из фото через веб-интерфейс
4. Скопируйте Avatar ID
5. Используйте его в скрипте:

```bash
python create_video_with_photo_and_audio.py \
    --avatar-id <avatar_id_из_веб_интерфейса> \
    --text "Ваш текст"
```

### Вариант 2: Использовать готовые аватары

```bash
# Получить список доступных аватаров
cd ..
python test_heygen_key.py

# Использовать один из аватаров
cd heygen
python create_video_with_photo_and_audio.py \
    --avatar-id <avatar_id_из_списка> \
    --text "Ваш текст"
```

### Вариант 3: Создать Instant Avatar из видео (если доступно)

Если у вас есть видео (2 минуты), можно попробовать создать Instant Avatar:

```python
from core.create_heygen_avatar import create_instant_avatar_from_video

avatar_id = create_instant_avatar_from_video(
    api_key=api_key,
    video_path="my_video.mp4",
    avatar_name="My Avatar"
)
```

## 📝 Обновление workflow

Если создание аватара из фото через API недоступно, используйте:

1. **Создайте аватар вручную** через веб-интерфейс HeyGen
2. **Скопируйте Avatar ID** из веб-интерфейса
3. **Используйте скрипт** с `--avatar-id` вместо `--photo`

Пример:
```bash
python create_video_with_photo_and_audio.py \
    --avatar-id c796d79ed69b4c259badf4a91017b144 \
    --text "Ваш текст для озвучки"
```

## 🔍 Проверка доступности endpoint

Если хотите проверить, доступен ли endpoint:

```bash
# Проверка через curl
curl -X POST "https://api.heygen.com/v1/avatar.create_from_photo" \
  -H "X-Api-Key: ваш_ключ" \
  -F "photo=@test.jpg" \
  -F "name=test"
```

Если получаете 404, endpoint недоступен.

