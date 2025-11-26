# Быстрая шпаргалка: Запуск скриптов HeyGen

## 🚀 Самый простой способ (рекомендуется)

```bash
cd 3_scripts/heygen
python create_video_with_photo_and_audio.py \
    --photo photos/person.jpg \
    --text "Ваш текст для озвучки"
```

---

## 📝 Основные команды

### 1. Загрузить фото и получить image_asset_id
```bash
python create_heygen_avatar_from_photo.py photo.jpg
```

### 2. Полный автоматический workflow (фото + текст)
```bash
python create_video_with_photo_and_audio.py \
    --photo photos/person.jpg \
    --text "Ваш текст"
```

### 3. Полный workflow (фото + аудио файл)
```bash
python create_video_with_photo_and_audio.py \
    --photo photos/person.jpg \
    --audio ../output/audio.mp3
```

### 4. С существующим аватаром + текст
```bash
python create_video_with_photo_and_audio.py \
    --avatar-id <avatar_id> \
    --text "Ваш текст"
```

### 5. Генерация видео с image_asset_id
```bash
python generate_video.py audio.mp3 --image-id <image_asset_id>
```

### 6. Простая загрузка фото
```bash
python upload_photo.py photo.jpg
```

---

## 📋 Параметры

### create_video_with_photo_and_audio.py
- `--photo` - Путь к фотографии
- `--avatar-id` - ID существующего аватара
- `--text` - Текст для озвучки
- `--text-file` - Файл с текстом
- `--audio` - Путь к аудио файлу
- `--name` - Имя для видео
- `--output` - Папка для сохранения (по умолчанию: ./output)
- `--wait-timeout` - Время ожидания в минутах (по умолчанию: 15)

### create_heygen_avatar_from_photo.py
- `photo` - Путь к фотографии (обязательно)
- `--name` - Имя для asset
- `--output` - Папка для сохранения

### generate_video.py
- `audio_path` - Путь к аудио файлу (обязательно)
- `--image-id` - image_asset_id
- `--background` - Тип фона: `image` или `color`
- `--wait-video` - Время ожидания видео в минутах
- `--download` - Автоматически скачать видео

---

## 📁 Структура папок

```
3_scripts/
├── heygen/
│   ├── photos/          # Поместите сюда фотографии
│   └── *.py            # Скрипты
├── output/              # Результаты
└── config/
    └── .env             # API ключи
```

---

## ⚡ Быстрые примеры

### Пример 1: Базовое использование
```bash
cd 3_scripts/heygen
python create_video_with_photo_and_audio.py \
    --photo photos/person.jpg \
    --text "Привет, меня зовут Иван"
```

### Пример 2: С текстом из файла
```bash
python create_video_with_photo_and_audio.py \
    --photo photos/person.jpg \
    --text-file ../examples/text.txt
```

### Пример 3: С существующим аудио
```bash
python create_video_with_photo_and_audio.py \
    --photo photos/person.jpg \
    --audio ../output/audio.mp3
```

### Пример 4: С настройками
```bash
python create_video_with_photo_and_audio.py \
    --photo photos/person.jpg \
    --text "Текст" \
    --name "Мое видео" \
    --output ./my_videos \
    --wait-timeout 20
```

---

## 🔑 Требования

1. **API ключи в `config/.env`:**
   - `HEYGEN_API_KEY`
   - `ELEVENLABS_API_KEY`
   - `ELEVENLABS_VOICE_ID`

2. **Формат фото:** JPG, PNG (минимум 512x512px)

3. **Запуск из папки:** `3_scripts/heygen`

---

## ⏱️ Время выполнения

- Загрузка фото: 5-10 сек
- Генерация озвучки: 10-30 сек
- Загрузка аудио: 5-10 сек
- Генерация видео: 5-15 мин
- **Итого: ~10-20 минут**

---

## 📚 Полная документация

См. [SCRIPTS_USAGE_GUIDE.md](./SCRIPTS_USAGE_GUIDE.md) для подробной информации.

