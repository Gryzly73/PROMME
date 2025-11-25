# Утилиты для проверки системы

Эта папка содержит вспомогательные скрипты для проверки и диагностики системы.

## Структура

```
utils/
├── api_keys/          # Тестирование API ключей
├── environment/       # Проверка окружения и .env файла
├── network/           # Проверка сети, IP, геолокации
├── tts/              # Тестирование TTS генерации
└── other/            # Прочие утилиты
```

---

## 📋 API Keys (`api_keys/`)

### `test_api_keys.py`
Универсальный тест валидности API ключей для различных сервисов.

**Поддерживаемые сервисы:**
- ElevenLabs
- OpenAI
- HeyGen

**Использование:**
```bash
# Тест конкретного сервиса
python utils/api_keys/test_api_keys.py --service elevenlabs
python utils/api_keys/test_api_keys.py --service openai
python utils/api_keys/test_api_keys.py --service heygen

# Тест всех доступных ключей
python utils/api_keys/test_api_keys.py --all
```

**Что проверяет:**
- Формат API ключа
- Наличие пробелов и переносов строк
- Placeholder значения
- Работоспособность ключа через реальный API запрос

---

## 🔧 Environment (`environment/`)

### `check_environment.py`
Проверка переменных окружения и формата .env файла.

**Использование:**
```bash
# Полная проверка (переменные + формат)
python utils/environment/check_environment.py

# Только проверка переменных
python utils/environment/check_environment.py --vars-only

# Только проверка формата .env
python utils/environment/check_environment.py --format-only
```

**Что проверяет:**
- Наличие обязательных переменных окружения
- Наличие опциональных переменных
- Формат значений в .env файле (кавычки, пробелы)
- Корректность загрузки через python-dotenv

**Обязательные переменные:**
- `ELEVENLABS_API_KEY`
- `ELEVENLABS_VOICE_ID`
- `HEYGEN_API_KEY`
- `HEYGEN_AVATAR_ID_1`

---

## 🌐 Network (`network/`)

### `check_network.py`
Проверка сетевых параметров и доступности API.

**Использование:**
```bash
# Все проверки
python utils/network/check_network.py

# Только IP/геолокация
python utils/network/check_network.py --ip

# Только тест API
python utils/network/check_network.py --api

# Curl-подобный тест
python utils/network/check_network.py --curl

# Продвинутый тест с разными заголовками
python utils/network/check_network.py --advanced
```

**Что проверяет:**
- IP адрес и геолокацию
- Страну, регион, город
- Доступность ElevenLabs API
- Редиректы и Cloudflare блокировки
- Различные варианты HTTP заголовков

---

## 🎤 TTS (`tts/`)

### `test_tts.py`
Тестирование TTS (Text-to-Speech) генерации.

**Поддерживаемые сервисы:**
- ElevenLabs TTS
- OpenAI TTS (включая тест качества русского произношения)

**Использование:**
```bash
# Тест ElevenLabs TTS
python utils/tts/test_tts.py --service elevenlabs

# Тест качества русского произношения OpenAI TTS
python utils/tts/test_tts.py --service openai --quality
```

**Что делает:**
- Тестирует генерацию аудио без использования endpoint списка голосов
- Для OpenAI: генерирует тестовые образцы всех голосов с русским текстом
- Сохраняет результаты в папку `output/`

---

## 🔍 Other (`other/`)

### `select_voice_manual.py`
Ручной выбор голоса ElevenLabs через веб-интерфейс (когда API недоступен).

**Использование:**
```bash
python utils/other/select_voice_manual.py
```

**Что делает:**
- Показывает известные русские голоса
- Открывает веб-интерфейс ElevenLabs
- Помогает сохранить Voice ID в .env файл

---

### `show_redirect_url.py`
Показывает URL редиректа и открывает статью об ограничениях.

**Использование:**
```bash
python utils/other/show_redirect_url.py
```

**Что делает:**
- Делает запрос к ElevenLabs API
- Показывает полную цепочку редиректов
- Анализирует финальный URL
- Предлагает открыть статью об ограничениях в браузере

---

### `check_hedra_api.py`
Проверка доступности и структуры Hedra API.

**Использование:**
```bash
python utils/other/check_hedra_api.py
```

**Что проверяет:**
- Существует ли публичный API у Hedra
- Какие endpoints доступны
- Какая структура запросов нужна
- Требуется ли авторизация

---

## 📝 Общие замечания

### Пути к .env файлу
Все утилиты автоматически ищут `.env` файл в `config/.env` относительно корня проекта `3_scripts/`.

### Кодировка
Все скрипты автоматически настраивают UTF-8 для Windows.

### Зависимости
Все утилиты используют стандартные библиотеки:
- `requests` - для HTTP запросов
- `python-dotenv` - для загрузки переменных окружения
- `pathlib` - для работы с путями

---

## 🔄 Миграция со старых скриптов

Старые скрипты из `temp_utils/` и корня `3_scripts/` были объединены и перемещены:

| Старый путь | Новый путь |
|------------|-----------|
| `test_api_key.py` | `utils/api_keys/test_api_keys.py` (объединен) |
| `test_openai_key.py` | `utils/api_keys/test_api_keys.py` (объединен) |
| `test_heygen_key.py` | `utils/api_keys/test_api_keys.py` (объединен) |
| `temp_utils/check_env.py` | `utils/environment/check_environment.py` (объединен) |
| `temp_utils/test_env_format.py` | `utils/environment/check_environment.py` (объединен) |
| `temp_utils/check_ip_simple.py` | `utils/network/check_network.py` (объединен) |
| `temp_utils/check_geolocation.py` | `utils/network/check_network.py` (объединен) |
| `temp_utils/test_curl_api.py` | `utils/network/check_network.py` (объединен) |
| `temp_utils/test_curl_advanced.py` | `utils/network/check_network.py` (объединен) |
| `temp_utils/test_tts_only.py` | `utils/tts/test_tts.py` (объединен) |
| `test_openai_russian_quality.py` | `utils/tts/test_tts.py` (объединен) |
| `temp_utils/select_voice_manual.py` | `utils/other/select_voice_manual.py` |
| `temp_utils/show_redirect_url.py` | `utils/other/show_redirect_url.py` |
| `alternatives/check_hedra_api.py` | `utils/other/check_hedra_api.py` |

**Все пути к `.env` файлу были исправлены автоматически.**

---

## 💡 Рекомендации по использованию

1. **При первой настройке проекта:**
   ```bash
   # Проверьте переменные окружения
   python utils/environment/check_environment.py
   
   # Проверьте все API ключи
   python utils/api_keys/test_api_keys.py --all
   ```

2. **При проблемах с API:**
   ```bash
   # Проверьте сеть и геолокацию
   python utils/network/check_network.py
   
   # Проверьте конкретный API ключ
   python utils/api_keys/test_api_keys.py --service elevenlabs
   ```

3. **При проблемах с TTS:**
   ```bash
   # Тест TTS генерации
   python utils/tts/test_tts.py --service elevenlabs
   
   # Для OpenAI - проверка качества русского
   python utils/tts/test_tts.py --service openai --quality
   ```

---

## 📚 Дополнительная информация

Все утилиты содержат подробные сообщения об ошибках и рекомендации по их решению. При возникновении проблем внимательно читайте вывод скриптов.

