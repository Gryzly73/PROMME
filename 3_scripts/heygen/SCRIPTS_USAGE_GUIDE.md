# Руководство по запуску скриптов HeyGen

Полное руководство по использованию всех скриптов для работы с HeyGen API.

---

## 📋 Содержание

1. [Быстрый старт](#быстрый-старт)
2. [Основные скрипты](#основные-скрипты)
3. [Вспомогательные скрипты](#вспомогательные-скрипты)
4. [Workflow примеры](#workflow-примеры)
5. [Часто задаваемые вопросы](#часто-задаваемые-вопросы)

---

## 🚀 Быстрый старт

### Самый простой способ - полный автоматический workflow:

```bash
cd 3_scripts/heygen

# 1. Поместите фото в папку photos/
# 2. Запустите скрипт с текстом
python create_video_with_photo_and_audio.py \
    --photo photos/my_photo.jpg \
    --text "Здравствуйте! Меня зовут Иван Петров..."
```

Этот скрипт автоматически:
- ✅ Загрузит фото в HeyGen
- ✅ Сгенерирует озвучку из текста
- ✅ Создаст видео с talking photo
- ✅ Дождется готовности видео

---

## 📝 Основные скрипты

### 1. `create_heygen_avatar_from_photo.py`

**Назначение:** Загружает фотографию в HeyGen как asset и получает `image_asset_id`.

**Использование:**
```bash
cd 3_scripts/heygen

# Базовое использование
python create_heygen_avatar_from_photo.py photo.jpg

# С указанием имени
python create_heygen_avatar_from_photo.py photo.jpg --name "Иван Петров"

# С указанием папки для сохранения
python create_heygen_avatar_from_photo.py photo.jpg --output ./my_output

# С относительным путем
python create_heygen_avatar_from_photo.py photos/person.jpg

# С абсолютным путем
python create_heygen_avatar_from_photo.py "C:/Users/Asus/Photos/person.jpg"
```

**Параметры:**
- `photo` (обязательный) - Путь к фотографии (JPG, PNG)
- `--name` (опционально) - Имя для asset (по умолчанию: имя файла)
- `--output` (опционально) - Папка для сохранения информации (по умолчанию: текущая папка)

**Результат:**
- `image_asset_id` - ID загруженного изображения
- Информация сохраняется в `image_assets.csv` и `image_assets.json`

**Пример вывода:**
```
✅ Фотография успешно загружена!
   Image Asset ID: abc123def456...
```

---

### 2. `create_video_with_photo_and_audio.py`

**Назначение:** Полный автоматический workflow для создания видео с talking photo и озвучкой.

**Использование:**

#### Вариант 1: Фото + текст (полный автоматический workflow)
```bash
cd 3_scripts/heygen

python create_video_with_photo_and_audio.py \
    --photo photos/person.jpg \
    --text "Здравствуйте! Меня зовут Иван Петров..."
```

#### Вариант 2: Фото + текст из файла
```bash
python create_video_with_photo_and_audio.py \
    --photo photos/person.jpg \
    --text-file ../examples/my_text.txt
```

#### Вариант 3: Фото + существующий аудио файл
```bash
python create_video_with_photo_and_audio.py \
    --photo photos/person.jpg \
    --audio ../output/audio.mp3
```

#### Вариант 4: Существующий аватар + текст
```bash
python create_video_with_photo_and_audio.py \
    --avatar-id a66c879839a94d28af6515b77954397e \
    --text "Ваш текст для озвучки"
```

#### Вариант 5: С указанием имени и папки вывода
```bash
python create_video_with_photo_and_audio.py \
    --photo photos/person.jpg \
    --text "Текст" \
    --name "Мое видео" \
    --output ./my_videos \
    --wait-timeout 20
```

**Параметры:**
- `--photo` - Путь к фотографии для создания аватара
- `--avatar-id` - ID существующего аватара (если не указан --photo)
- `--text` - Текст для озвучки (если не указан --audio)
- `--text-file` - Файл с текстом для озвучки
- `--audio` - Путь к существующему аудио файлу (если не указан --text)
- `--name` - Имя для аватара и видео (по умолчанию: из имени фото или "video")
- `--output` - Папка для сохранения файлов (по умолчанию: ./output)
- `--wait-timeout` - Максимальное время ожидания видео в минутах (по умолчанию: 15)

**Результат:**
- Video URL - ссылка на готовое видео
- Video ID - ID видео в HeyGen
- Информация сохраняется в `video_info.txt`

**Время выполнения:**
- Загрузка фото: 5-10 секунд
- Генерация озвучки: 10-30 секунд
- Загрузка аудио: 5-10 секунд
- Генерация видео: 5-15 минут
- **Итого: ~10-20 минут**

---

### 3. `generate_video.py`

**Назначение:** Генерирует видео используя уже загруженные `image_asset_id` и аудио файл.

**Использование:**

#### Вариант 1: С указанием image_asset_id
```bash
cd 3_scripts/heygen

python generate_video.py audio.mp3 --image-id abc123def456...
```

#### Вариант 2: Автоматическая загрузка image_asset_id из файла
```bash
# Создайте файл image_asset_id.txt с ID
echo "abc123def456..." > image_asset_id.txt

# Запустите скрипт
python generate_video.py audio.mp3
```

#### Вариант 3: С настройками фона и ожидания
```bash
python generate_video.py audio.mp3 \
    --image-id abc123def456... \
    --background color \
    --wait-time 60 \
    --wait-video 20 \
    --download
```

**Параметры:**
- `audio_path` (обязательный) - Путь к аудио файлу
- `--image-id` - image_asset_id (если не указан, загружается из `image_asset_id.txt`)
- `--wait-time` - Время ожидания обработки изображения в секундах (по умолчанию: 30)
- `--background` - Тип фона: `image` (фон из изображения) или `color` (черный) (по умолчанию: image)
- `--wait-video` - Время ожидания готовности видео в минутах (по умолчанию: 15)
- `--download` - Автоматически скачать видео когда готово

**Результат:**
- Video ID - ID созданного видео
- Video URL - ссылка на готовое видео (если указан --wait-video)
- Скачанное видео (если указан --download)

---

### 4. `upload_photo.py`

**Назначение:** Простая загрузка фотографии в HeyGen.

**Использование:**
```bash
cd 3_scripts/heygen

# Базовое использование
python upload_photo.py photo.jpg

# С относительным путем
python upload_photo.py photos/my_photo.png

# С абсолютным путем
python upload_photo.py "C:/Users/Asus/Photos/person.jpg"
```

**Параметры:**
- `photo_path` (обязательный) - Путь к изображению

**Результат:**
- `image_asset_id` - ID загруженного изображения
- Сохраняется в `image_asset_id.txt`

---

## 🔧 Вспомогательные скрипты

### 5. `create_talking_photo.py`

**Назначение:** Пытается создать talking photo из image_asset_id (может быть недоступно согласно документации).

**Использование:**
```bash
cd 3_scripts/heygen

# С указанием image_asset_id
python create_talking_photo.py abc123def456...

# Или из файла
echo "abc123def456..." > image_asset_id.txt
python create_talking_photo.py
```

**Примечание:** 
⚠️ Согласно документации HeyGen API, endpoints для создания talking photo могут быть недоступны. 
Рекомендуется использовать `image_asset_id` напрямую в генерации видео.

---

## 🔄 Workflow примеры

### Пример 1: Полный автоматический workflow (рекомендуется)

```bash
cd 3_scripts/heygen

# 1. Поместите фото в папку photos/
# 2. Запустите скрипт
python create_video_with_photo_and_audio.py \
    --photo photos/person.jpg \
    --text "Здравствуйте! Меня зовут Иван Петров. Я работаю в компании PROMME..."
```

### Пример 2: Пошаговый workflow

```bash
cd 3_scripts/heygen

# Шаг 1: Загрузить фото
python create_heygen_avatar_from_photo.py photos/person.jpg --name "Иван"
# Запомните Image Asset ID из вывода

# Шаг 2: Сгенерировать озвучку (из другой папки)
cd ..
python core/generate_audio.py --text "Ваш текст" --output ./output
# Запомните путь к созданному MP3 файлу

# Шаг 3: Создать видео
cd heygen
python generate_video.py \
    ../output/audio.mp3 \
    --image-id <image_asset_id_из_шага_1> \
    --wait-video 20
```

### Пример 3: Массовое создание видео

```bash
cd 3_scripts/heygen

# Создайте файл с текстами для каждого фото
for photo in photos/*.jpg; do
    name=$(basename "$photo" .jpg)
    python create_video_with_photo_and_audio.py \
        --photo "$photo" \
        --text-file "../texts/${name}.txt" \
        --name "$name" \
        --output "./videos/$name"
done
```

### Пример 4: Использование существующего аватара

```bash
cd 3_scripts/heygen

# Если у вас уже есть avatar_id из config/.env
python create_video_with_photo_and_audio.py \
    --avatar-id a66c879839a94d28af6515b77954397e \
    --text "Новый текст для озвучки"
```

---

## 📁 Структура файлов

### Входные файлы:
```
3_scripts/
├── heygen/
│   ├── photos/              # Поместите сюда фотографии
│   │   ├── person1.jpg
│   │   └── person2.png
│   └── image_asset_id.txt   # Автоматически создается
├── examples/
│   └── my_text.txt          # Тексты для озвучки
└── config/
    └── .env                  # API ключи
```

### Выходные файлы:
```
3_scripts/
├── heygen/
│   ├── image_assets.csv     # Таблица загруженных изображений
│   ├── image_assets.json    # JSON с информацией об изображениях
│   └── image_asset_id.txt   # Последний image_asset_id
└── output/
    ├── audio.mp3            # Сгенерированное аудио
    ├── video_info.txt       # Информация о видео
    └── video.mp4            # Скачанное видео (если --download)
```

---

## ⚙️ Настройка окружения

### 1. API ключи в `config/.env`:

```env
# HeyGen API
HEYGEN_API_KEY=your_heygen_api_key_here

# ElevenLabs API (для генерации озвучки)
ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
ELEVENLABS_VOICE_ID=your_voice_id_here

# Существующие аватары (опционально)
HEYGEN_AVATAR_ID_1=existing_avatar_id_1
HEYGEN_AVATAR_ID_2=existing_avatar_id_2
```

### 2. Структура папок:

```bash
# Создайте необходимые папки
mkdir -p 3_scripts/heygen/photos
mkdir -p 3_scripts/output
mkdir -p 3_scripts/examples
```

---

## ❓ Часто задаваемые вопросы

### Q: Какой формат фото поддерживается?
**A:** JPG, JPEG, PNG. Рекомендуемый размер: минимум 512x512 пикселей.

### Q: Сколько времени занимает создание видео?
**A:** 
- Загрузка фото: 5-10 секунд
- Генерация озвучки: 10-30 секунд
- Загрузка аудио: 5-10 секунд
- Генерация видео: 5-15 минут
- **Итого: ~10-20 минут**

### Q: Можно ли использовать существующий аватар?
**A:** Да, используйте параметр `--avatar-id` вместо `--photo`.

### Q: Где сохраняются результаты?
**A:** 
- Информация об изображениях: `heygen/image_assets.csv` и `image_assets.json`
- Информация о видео: `output/video_info.txt`
- Видео файлы: в папке, указанной в `--output` (по умолчанию: `./output`)

### Q: Что делать, если скрипт выдает ошибку 404?
**A:** Согласно документации HeyGen API, некоторые endpoints могут быть недоступны. 
Используйте правильный workflow: загрузите фото как asset → используйте `image_asset_id` в генерации видео.

### Q: Можно ли использовать текст из файла?
**A:** Да, используйте параметр `--text-file` вместо `--text`.

### Q: Как скачать готовое видео автоматически?
**A:** В скрипте `generate_video.py` используйте параметр `--download`.

---

## 🔗 Полезные ссылки

- [Документация HeyGen API](https://docs.heygen.com/docs/quick-start)
- [Анализ соответствия документации](./HEYGEN_API_COMPLIANCE_ANALYSIS.md)
- [Быстрый старт](./QUICK_START.md)

---

## 📝 Примечания

1. **Все скрипты должны запускаться из папки `3_scripts/heygen`** или с указанием полного пути.

2. **API ключи должны быть в `config/.env`** - скрипты автоматически загружают их.

3. **Фотографии должны быть в формате JPG или PNG** - другие форматы могут не поддерживаться.

4. **Согласно документации HeyGen API**, создание аватара из фото через прямой endpoint недоступно. 
   Правильный workflow: загрузка фото как asset → использование `image_asset_id` в генерации видео.

---

**Последнее обновление:** 2025-01-27

