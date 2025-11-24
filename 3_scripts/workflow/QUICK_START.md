# Быстрый старт

## Просмотр доступных голосов:

```bash
python workflow/main.py --list-voices
```

## Одна команда для всего процесса:

```bash
python workflow/main.py --text-file examples/driver.txt --photo driver.jpg
```

## С выбором голоса:

```bash
python workflow/main.py --text-file examples/driver.txt --photo driver.jpg --voice-name Sarah
```

## Что происходит:

1. ✅ Генерация аудио из текста (ElevenLabs)
2. ✅ Генерация видео с аватаром (D-ID)
3. ✅ Создание анимированного фона (Кен-Бёрнс)
4. ✅ Композитинг финального видео

## Результат:

- Финальное видео: `final_video_TIMESTAMP.mp4` (или указанное в `--output`)
- Промежуточные файлы: `workflow/temp/TIMESTAMP/`

## Примеры:

```bash
# Простой запуск
python workflow/main.py --text "Привет!" --photo driver.jpg

# Из файла
python workflow/main.py --text-file examples/driver.txt --photo driver.jpg

# С настройками
python workflow/main.py \
    --text-file examples/driver.txt \
    --photo driver.jpg \
    --output my_video.mp4 \
    --trim-audio \
    --prepare-image
```

## Требования:

- API ключи в `config/.env`:
  - `ELEVENLABS_API_KEY`
  - `ELEVENLABS_VOICE_ID`
  - `D_ID_API_KEY`
  - `CLOUDINARY_URL` (опционально, для автоматической загрузки)

