# Генерация вертикального видео 9:16 через HeyGen

## ⚠️ Важно: Требуется создание Talking Photo вручную

HeyGen API не поддерживает автоматическое создание talking photo. Нужно создать его через веб-интерфейс.

## Пошаговая инструкция:

### Шаг 1: Создайте Talking Photo через веб-интерфейс

1. Откройте https://www.heygen.com/app/talking-photo
2. Войдите в свой аккаунт
3. Загрузите ваше фото (`driver.jpg`)
4. Дождитесь создания talking photo (1-3 минуты)
5. Скопируйте **Talking Photo ID** из интерфейса

### Шаг 2: Сохраните Talking Photo ID

Создайте файл `talking_photo_id.txt` в папке `heygen/` и вставьте ID:

```
your_talking_photo_id_here
```

### Шаг 3: Запустите генерацию видео

```bash
cd 3_scripts/heygen
python generate_video.py ../../audio_driver.mp3 --background image --download
```

Скрипт автоматически:
- Загрузит аудио
- Использует talking_photo_id из файла
- Создаст вертикальное видео 9:16 (720x1280)
- Сохранит фон из изображения
- Скачает готовое видео

## Параметры:

- `--background image` - использовать фон из изображения (рекомендуется)
- `--background color` - черный фон
- `--download` - автоматически скачать видео когда готово
- `--wait-video 15` - время ожидания готовности видео (минуты)

## Альтернатива: Использовать готовый Talking Photo ID

Если у вас уже есть talking_photo_id, создайте файл `talking_photo_id.txt`:

```bash
echo "your_talking_photo_id" > heygen/talking_photo_id.txt
```



