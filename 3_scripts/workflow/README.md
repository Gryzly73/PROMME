# Workflow для создания видео с говорящим аватаром

Единая точка запуска для полного процесса создания видео:
1. Генерация аудио из текста (ElevenLabs)
2. Генерация видео с аватаром (D-ID)
3. Создание анимированного фона (Кен-Бёрнс)
4. Композитинг финального видео

## Требования

### API ключи (в `config/.env`):
- `ELEVENLABS_API_KEY` - для генерации аудио
- `ELEVENLABS_VOICE_ID` - ID голоса ElevenLabs
- `D_ID_API_KEY` - для генерации видео с аватаром
- `CLOUDINARY_URL` (опционально) - для автоматической загрузки файлов

### Python пакеты:
```bash
pip install requests python-dotenv moviepy==1.0.3 opencv-python numpy
```

## Использование

### Просмотр доступных голосов:
```bash
python workflow/main.py --list-voices
```

### Базовое использование:
```bash
python workflow/main.py --text "Ваш текст здесь" --photo driver.jpg
```

### С выбором голоса по имени:
```bash
python workflow/main.py --text "Ваш текст" --photo driver.jpg --voice-name Sarah
```

### С выбором голоса по ID:
```bash
python workflow/main.py --text "Ваш текст" --photo driver.jpg --voice-id EXAVITQu4vr4xnSDxMaL
```

### Из файла с текстом:
```bash
python workflow/main.py --text-file examples/driver.txt --photo driver.jpg
```

### С настройками:
```bash
python workflow/main.py \
    --text-file examples/driver.txt \
    --photo driver.jpg \
    --output my_video.mp4 \
    --duration 15 \
    --trim-audio \
    --voice-name Sarah
```

### Вертикальное видео 9:16:
```bash
python workflow/main.py \
    --text-file examples/driver.txt \
    --photo driver.jpg \
    --prepare-image \
    --resolution 720x1280 \
    --background original \
    --voice-name Laura
```

## Параметры

### Обязательные:
- `--text` или `--text-file` - текст для озвучки
- `--photo` - путь к фото

### Опциональные:
- `--output` - путь для финального видео (по умолчанию: `final_video_TIMESTAMP.mp4`)
- `--audio-output` - папка для сохранения аудио (по умолчанию: `./output`)
- `--duration` - длительность видео в секундах (по умолчанию: определяется из аудио)

### Параметры выбора голоса:
- `--voice-id` - Voice ID ElevenLabs (например: `EXAVITQu4vr4xnSDxMaL`)
- `--voice-name` - Имя голоса из библиотеки (например: `Sarah`, `Laura`, `George`)
- `--list-voices` - Показать список доступных голосов и выйти

**Примечание:** Если не указан `--voice-id` или `--voice-name`, используется `ELEVENLABS_VOICE_ID` из `config/.env`

### Параметры D-ID:
- `--trim-audio` - обрезать аудио в 2 раза перед генерацией
- `--prepare-image` - подготовить изображение для формата 9:16
- `--resolution` - разрешение видео (например: `720x1280`)
- `--background` - тип фона (`original`/`color`/`blur`/`transparent` или hex-цвет)

### Параметры Кен-Бёрнс:
- `--ken-burns-zoom` - величина zoom (по умолчанию: `0.1`)
- `--ken-burns-pan-x` - горизонтальное смещение (по умолчанию: `20`)
- `--ken-burns-pan-y` - вертикальное смещение (по умолчанию: `-10`)
- `--camera-shake` - интенсивность движения камеры (по умолчанию: `2.0`)

## Структура

```
workflow/
  __init__.py      - Инициализация модуля
  main.py          - Главный скрипт (точка входа)
  temp/            - Временные файлы (создается автоматически)
  README.md        - Документация
```

## Процесс работы

1. **Генерация аудио** - создает MP3 файл через ElevenLabs API
2. **Генерация видео с аватаром** - создает видео с говорящим лицом через D-ID API
3. **Создание анимированного фона** - создает видео из фото с эффектом Кен-Бёрнс
4. **Композитинг** - накладывает аватар на анимированный фон

Все промежуточные файлы сохраняются в `workflow/temp/TIMESTAMP/` для отладки.

## Примеры

### Простой пример:
```bash
python workflow/main.py --text "Привет! Это тестовое видео." --photo driver.jpg
```

### Полный пример с настройками:
```bash
python workflow/main.py \
    --text-file examples/driver.txt \
    --photo driver.jpg \
    --output final_video.mp4 \
    --trim-audio \
    --prepare-image \
    --resolution 720x1280 \
    --background original \
    --ken-burns-zoom 0.15 \
    --camera-shake 3.0
```

