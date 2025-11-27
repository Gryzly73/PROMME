# Hedra Legacy Character Workflow (v2)

Этот вариант основывается на **legacy API** Hedra (`/api/v1/...`) и позволяет:

1. загрузить аудио (`POST /v1/audio`) и изображение (`POST /v1/portrait`);
2. запустить генерацию персонажа 2-го поколения (`POST /v1/characters`);
3. при желании — опросить состояние проекта (`GET /v1/projects/{jobId}`) до готовности.

> 📚 Полезные ссылки: [Upload audio](https://www.hedra.com/docs/legacy-api-reference/audio/upload-audio), [Upload image](https://www.hedra.com/docs/legacy-api-reference/portrait/upload-image), [Initialize character generation](https://www.hedra.com/docs/legacy-api-reference/characters/initialize-character-generation)

## Требования

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) или любой другой способ установки зависимостей
- Переменная окружения `HEDRA_API_KEY` (можно хранить в `.env`)

## Установка

```bash
cd 3_scripts/hedra-api-starter_v2
uv sync
```

## Скрипт `legacy_character_workflow.py`

Запуск:

```bash
uv run legacy_character_workflow.py \
    --image ..\assets\portrait.jpg \
    --aspect-ratio 9:16 \
    --audio-file ..\output\voiceover.mp3 \
    --prompt "Neutral corporate spokesperson" \
    --wait
```

Поддерживаемые режимы:

| Источник речи | Что нужно |
| ------------- | --------- |
| Готовое аудио | `--audio-file` или `--audio-url` |
| TTS Hedra    | `--text` + `--voice-id` (без `--audio-file`) |

Основные аргументы:

- `--image` или `--image-url` — исходное фото (jpg/png). При указании пути файл загружается через `/v1/portrait`.  
- `--aspect-ratio` — желаемый кадр (`1:1`, `9:16`, `16:9`).  
- `--audio-file` / `--audio-url` — дорожка для липсинка (загрузка в `/v1/audio`).  
- `--text` + `--voice-id` — включают режим `audioSource=tts`.  
- `--prompt`, `--seed` — стилистика генерации.  
- `--avatar-prompt`, `--avatar-seed` — дополнительные указания для Hedra (поле `avatarImageInput`).  
- `--wait` — опционально ждёт завершения и выводит статус проекта из `/v1/projects/{jobId}`.  
- `--output-dir`, `--output-name` — куда и под каким именем сохранять финальное видео (работает только с `--wait`, при наличии `downloadUrl`).

Вывод:

- ID созданного задания (`jobId`) всегда печатается.
- Если включён `--wait`, скрипт регулярно опрашивает статус. Когда Hedra вернёт `downloadUrl`/`videoUrl`, файл автоматически скачивается в указанную папку (по умолчанию `./output`).

> Скрипт не затрагивает текущую папку `hedra-api-starter`: оба подхода можно использовать параллельно.

## Скрипт `fetch_models.py`

Вспомогательная утилита, которая делает `GET https://api.hedra.com/web-app/public/models` и сохраняет ответ в JSON:

```bash
uv run fetch_models.py --output hedra_models.json --pretty
```

Требует `HEDRA_API_KEY` в окружении/.env. Параметр `--pretty` включает форматирование с отступами.

