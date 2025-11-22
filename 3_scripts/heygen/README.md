# Работа с HeyGen аватарами

## Структура папок

```
heygen/
├── photos/              # Папка для исходных фотографий
├── avatars.csv          # Таблица с информацией о созданных аватарах
└── avatars.json         # JSON файл с информацией об аватарах
```

## Использование

### Создание аватара из фотографии

```bash
# Из папки heygen (скрипт находится здесь)
cd heygen
python create_heygen_avatar_from_photo.py photos/my_photo.jpg

# С указанием имени аватара
python create_heygen_avatar_from_photo.py photos/my_photo.jpg --name "Мой аватар"

# Из родительской папки (3_scripts)
cd ..
python heygen/create_heygen_avatar_from_photo.py heygen/photos/my_photo.jpg

# Фото в другой папке
python create_heygen_avatar_from_photo.py ../images/photo.jpg
```

### Параметры

- `photo` - Путь к фотографии (обязательный)
- `--name` - Имя аватара (опционально, по умолчанию: имя файла)
- `--output` - Папка для сохранения (по умолчанию: текущая папка `heygen`)

## Формат фотографии

- **Формат:** JPG, JPEG, PNG
- **Рекомендации:**
  - Хорошее освещение
  - Нейтральный фон
  - Лицо четко видно
  - Размер: минимум 512x512 пикселей

## Результат

После создания аватара вы получите:

1. **Avatar ID** - для использования в API
2. **Preview URL** - ссылка на превью видео аватара
3. **Preview Image URL** - ссылка на превью изображения
4. **Информация в таблице** - сохранена в `avatars.csv` и `avatars.json`

## Использование Avatar ID

После создания аватара добавьте его ID в `config/.env`:

```env
HEYGEN_AVATAR_ID_1=<avatar_id>
```

## Таблица аватаров

Файл `avatars.csv` содержит:
- Дата создания
- Avatar ID
- Имя аватара
- Путь к исходной фотографии
- Preview URL
- Preview Image URL
- Статус

## Примеры

### Пример 1: Создание аватара (из папки heygen)
```bash
cd 3_scripts/heygen
python create_heygen_avatar_from_photo.py photos/person.jpg --name "Иван Петров"
```

### Пример 2: Создание аватара (из папки 3_scripts)
```bash
cd 3_scripts
python heygen/create_heygen_avatar_from_photo.py heygen/photos/person.jpg --name "Иван Петров"
```

### Пример 3: Массовое создание
```bash
# Из папки heygen
cd 3_scripts/heygen
for photo in photos/*.jpg; do
    python create_heygen_avatar_from_photo.py "$photo"
done
```

## Создание видео с аватаром и озвучкой

### Полный workflow

Скрипт `create_video_with_photo_and_audio.py` выполняет все шаги автоматически:

1. Создает аватар из фото (или использует существующий)
2. Генерирует озвучку из текста (или использует существующий аудио)
3. Загружает аудио в HeyGen
4. Генерирует видео с аватаром
5. Ждет готовности видео

### Примеры использования

#### 1. Полный workflow (фото + текст):
```bash
cd heygen
python create_video_with_photo_and_audio.py --photo photos/person.jpg --text "Ваш текст для озвучки"
```

#### 2. С существующим аватаром:
```bash
python create_video_with_photo_and_audio.py --avatar-id <id> --text "Ваш текст"
```

#### 3. С существующим аудио файлом:
```bash
python create_video_with_photo_and_audio.py --photo photos/person.jpg --audio ../output/audio.mp3
```

#### 4. Из текстового файла:
```bash
python create_video_with_photo_and_audio.py --photo photos/person.jpg --text-file ../examples/my_text.txt
```

### Параметры

- `--photo` - Путь к фотографии для создания аватара
- `--avatar-id` - ID существующего аватара (вместо --photo)
- `--text` - Текст для озвучки
- `--text-file` - Файл с текстом для озвучки
- `--audio` - Путь к существующему аудио файлу
- `--name` - Имя для аватара и видео
- `--output` - Папка для сохранения (по умолчанию: ./output)
- `--wait-timeout` - Максимальное время ожидания видео в минутах (по умолчанию: 15)

### Результат

После выполнения вы получите:
- **Video URL** - ссылка на готовое видео
- **Video ID** - ID видео в HeyGen
- **Информация в файле** - `video_info.txt` с деталями

### Время выполнения

- Создание аватара: 1-3 минуты
- Генерация озвучки: 10-30 секунд
- Загрузка аудио: 5-10 секунд
- Генерация видео: 5-15 минут
- **Итого: ~10-20 минут**

## Примечания

- Создание аватара может занять несколько минут
- Генерация видео может занять 5-15 минут
- Убедитесь, что `HEYGEN_API_KEY` установлен в `config/.env`
- Убедитесь, что `ELEVENLABS_API_KEY` и `ELEVENLABS_VOICE_ID` установлены для генерации озвучки
- Все созданные аватары и видео сохраняются в вашем аккаунте HeyGen

