# Hedra AI - Генерация видео из фото и аудио

Простой кейс для работы с Hedra AI API: **фото + звуковой файл → Hedra → видеофайл на выходе**

Без постобработки, просто получаем результат от Hedra.

## Требования

1. **API ключ Hedra**
   - Зарегистрируйтесь на https://www.hedra-ai.com
   - Получите API ключ
   - Добавьте в `config/.env`: `HEDRA_API_KEY=your_key`

2. **Python зависимости**
   ```bash
   pip install requests python-dotenv
   ```

## Использование

```bash
# Базовое использование
python hedra/generate_video.py <photo.jpg> <audio.mp3>

# С указанием выходного файла
python hedra/generate_video.py <photo.jpg> <audio.mp3> <output.mp4>
```

### Примеры

```bash
# Из папки 3_scripts
python hedra/generate_video.py driver.jpg audio_driver.mp3

# С указанием выходного файла
python hedra/generate_video.py driver.jpg audio_driver.mp3 hedra_output.mp4

# С файлами из другой папки
python hedra/generate_video.py ../examples/Rusl.jpg ../alternatives/audio_driver.mp3
```

## Процесс работы

1. **Загрузка фото** - Фото загружается в Hedra
2. **Загрузка аудио** - Аудио файл загружается в Hedra
3. **Генерация видео** - Hedra создает видео с говорящим персонажем
4. **Ожидание готовности** - Скрипт ждет завершения генерации (до 10 минут)
5. **Скачивание видео** - Готовое видео скачивается и сохраняется локально

## Особенности

- ✅ Прямая генерация из фото и аудио
- ✅ Без постобработки - получаем результат как есть от Hedra
- ✅ Автоматическое скачивание готового видео
- ✅ Использует актуальные endpoints из рабочего GitHub репозитория
- ✅ Поддержка модели Character-3 с продвинутой анимацией фона

## API Endpoints

Скрипт использует следующие Hedra API endpoints (из [рабочего GitHub репозитория](https://github.com/ShmuelRonen/ComfyUI_Hedra)):

- **Base URL**: `https://api.hedra.com/web-app/public`
- `/assets` - Загрузка файлов (фото и аудио)
- `/generations` - Создание и мониторинг генераций видео
- `/models` - Получение доступных моделей AI

## Примечания

✅ **API доступен**: Hedra предоставляет публичный REST API для платных подписчиков.

**Требования для доступа:**
1. Аккаунт на Hedra (https://www.hedra-ai.com)
2. Платная подписка (Creator tier или выше)
3. API ключ (начинается с `sk_h`)

**Альтернативы:**
- **D-ID** - проверенный API с прямой генерацией (`alternatives/d_id_generate.py`)
- **HeyGen** - требует создание talking photo (`heygen/`)

## Структура файлов

```
hedra/
├── __init__.py          # Модуль Python
├── generate_video.py    # Основной скрипт генерации
└── README.md           # Эта документация
```

## Отладка

Если возникают ошибки:

1. **Проверьте API ключ**
   ```bash
   echo $HEDRA_API_KEY  # или проверьте config/.env
   ```

2. **Проверьте доступность API**
   ```bash
   python alternatives/check_hedra_api.py
   ```

3. **Проверьте формат файлов**
   - Фото: JPG, PNG
   - Аудио: MP3, WAV

4. **Проверьте логи**
   - Скрипт выводит подробную информацию о каждом шаге
   - При ошибках показывается ответ API

## Лицензия и ограничения

- Hedra предоставляет 400 бесплатных кредитов в месяц
- Это примерно 1 минута видео
- Проверьте актуальные лимиты на сайте Hedra

