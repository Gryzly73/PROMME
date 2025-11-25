# 📖 Описание папки `eleven_labs`

## 🎯 Назначение

Папка `eleven_labs` содержит локальную библиотеку голосов ElevenLabs, используемую в проекте для генерации речи. Библиотека включает метаданные о доступных голосах и примеры аудио-файлов для прослушивания.

---

## 📁 Структура папки

```
eleven_labs/
├── voice_library/          # Папка с MP3 файлами примеров голосов
│   ├── Adam_pNInz6ob.mp3
│   ├── Alice_Xb7hH8MS.mp3
│   ├── Bill_pqHfZKP7.mp3
│   ├── Brian_nPczCjzI.mp3
│   ├── Callum_N2lVS1w4.mp3
│   ├── Charlie_IKne3meq.mp3
│   ├── Chris_iP95p4xo.mp3
│   ├── Clyde_2EiwWnXF.mp3
│   ├── Daniel_onwK4e9Z.mp3
│   ├── Eric_cjVigY5q.mp3
│   ├── George_JBFqnCBs.mp3
│   ├── Harry_SOYHLrjz.mp3
│   ├── Jessica_cgSgspJ2.mp3
│   ├── Laura_FGY2WhTY.mp3
│   ├── Liam_TX3LPaxm.mp3
│   ├── Lily_pFZP5JQG.mp3
│   ├── Matilda_XrExE9yK.mp3
│   ├── River_SAz9YHcv.mp3
│   ├── Roger_CwhRBWXz.mp3
│   ├── Sarah_EXAVITQu.mp3
│   └── Will_bIHbv24M.mp3
├── voice_library.csv        # CSV файл с данными о голосах
├── voice_library.json       # JSON файл с данными о голосах (приоритетный)
├── voice_library.txt        # Текстовый файл с описанием голосов
└── README.md                # Этот файл
```

---

## 📄 Описание файлов

### 1. `voice_library.json` (приоритетный)

**Формат:** JSON массив объектов

**Структура записи:**
```json
{
  "voice_id": "EXAVITQu4vr4xnSDxMaL",
  "name": "Sarah",
  "filename": "Sarah_EXAVITQu.mp3",
  "file_size": 216129,
  "gender": "female",
  "age": "young",
  "accent": "american",
  "description": "Young adult woman with a confident and warm, mature quality...",
  "category": "premade",
  "preview_url": "https://storage.googleapis.com/eleven-public-prod/..."
}
```

**Поля:**
- `voice_id` - Уникальный идентификатор голоса (используется в API)
- `name` - Имя голоса (для поиска по имени)
- `filename` - Имя файла примера в папке `voice_library/`
- `file_size` - Размер файла примера в байтах
- `gender` - Пол: `male`, `female`, `neutral`
- `age` - Возраст: `young`, `middle_aged`
- `accent` - Акцент: `american`, `british`, `australian` и т.д.
- `description` - Описание голоса и его применения
- `category` - Категория: `premade` (готовые голоса)
- `preview_url` - URL для прослушивания примера онлайн

**Использование:**
- Приоритетный источник данных для загрузки библиотеки
- Используется модулем `workflow/voice_utils.py`
- Более полная информация, чем в CSV

---

### 2. `voice_library.csv` (резервный)

**Формат:** CSV с заголовками

**Столбцы:**
- `№` - Порядковый номер
- `Voice ID` - Уникальный идентификатор голоса
- `Имя голоса` - Имя голоса
- `Файл` - Имя файла примера
- `Размер (байт)` - Размер файла
- `Пол` - Пол голоса
- `Описание` - Описание голоса
- `Категория` - Категория голоса
- `Возраст` - Возрастная группа

**Использование:**
- Резервный источник данных (если JSON недоступен)
- Используется модулем `workflow/voice_utils.py` как fallback
- Может быть обновлен вручную или через скрипты

---

### 3. `voice_library.txt` (для чтения)

**Формат:** Текстовый файл с форматированным выводом

**Содержимое:**
- Заголовок с датой создания
- Список всех голосов с подробной информацией
- Удобен для быстрого просмотра без парсинга JSON/CSV

**Пример записи:**
```
3. Sarah
   Voice ID: EXAVITQu4vr4xnSDxMaL
   Файл: Sarah_EXAVITQu.mp3
   Размер: 216,129 байт
   Пол: female
   Описание: Young adult woman with a confident and warm...
```

**Использование:**
- Для быстрого просмотра доступных голосов
- Может быть сгенерирован скриптом `download_russian_voices.py`

---

### 4. `voice_library/` (папка с примерами)

**Содержимое:** MP3 файлы с примерами голосов

**Формат имени файла:** `{Имя}_{Voice_ID}.mp3`

**Примеры:**
- `Sarah_EXAVITQu.mp3` - пример голоса Sarah
- `Clyde_2EiwWnXF.mp3` - пример голоса Clyde

**Назначение:**
- Локальные примеры для прослушивания голосов
- Используются для выбора подходящего голоса
- Могут быть сгенерированы скриптом `download_russian_voices.py`

**Размер файлов:** ~200-250 КБ каждый (примерно 8-10 секунд аудио)

---

## 🔧 Использование в проекте

### Загрузка библиотеки

Библиотека загружается через модуль `workflow/voice_utils.py`:

```python
from workflow.voice_utils import load_voice_library, find_voice_by_name, list_voices

# Загрузить все голоса
voices = load_voice_library()

# Найти голос по имени
voice = find_voice_by_name("Sarah")
if voice:
    voice_id = voice["voice_id"]  # EXAVITQu4vr4xnSDxMaL

# Показать список голосов
list_voices()
```

### Приоритет загрузки

1. **JSON файл** (`voice_library.json`) - приоритетный источник
2. **CSV файл** (`voice_library.csv`) - используется как fallback
3. **Пустой список** - если оба файла недоступны

### Поиск голосов

**По имени:**
```python
voice = find_voice_by_name("Sarah")
# Регистронезависимый поиск, поддерживает частичное совпадение
```

**По фильтрам:**
```python
list_voices(filter_gender="female", filter_age="young")
```

---

## 📊 Статистика

- **Всего голосов:** 21
- **Мужские голоса:** ~12
- **Женские голоса:** ~8
- **Нейтральные голоса:** ~1
- **Категория:** Все голоса - `premade` (готовые голоса ElevenLabs)

---

## 🔄 Обновление библиотеки

### Автоматическое обновление

Используйте скрипт `download_russian_voices.py`:

```bash
python download_russian_voices.py
```

**Что делает скрипт:**
1. Получает список голосов через ElevenLabs API
2. Фильтрует русские голоса (или все доступные)
3. Генерирует примеры аудио для каждого голоса
4. Сохраняет примеры в `voice_library/`
5. Создает/обновляет `voice_library.csv`, `voice_library.json`, `voice_library.txt`

### Ручное обновление

1. **Обновить JSON:**
   - Отредактировать `voice_library.json` вручную
   - Или использовать API для получения списка голосов

2. **Обновить CSV:**
   - Отредактировать `voice_library.csv` в Excel или текстовом редакторе
   - Сохранить в формате CSV с UTF-8 кодировкой

3. **Добавить примеры:**
   - Скачать примеры с ElevenLabs или сгенерировать через API
   - Сохранить в папку `voice_library/` с правильным именем

---

## 💡 Примеры использования

### Пример 1: Выбор голоса по имени

```python
from workflow.voice_utils import find_voice_by_name

# Найти голос
voice = find_voice_by_name("Sarah")
if voice:
    voice_id = voice["voice_id"]
    print(f"Найден голос: {voice['name']} (ID: {voice_id})")
else:
    print("Голос не найден")
```

### Пример 2: Использование в workflow

```bash
# Использование Voice ID
python workflow/main.py --text "Привет!" --photo image.jpg --voice-id EXAVITQu4vr4xnSDxMaL

# Использование имени голоса
python workflow/main.py --text "Привет!" --photo image.jpg --voice-name Sarah
```

### Пример 3: Просмотр доступных голосов

```bash
# Показать все голоса
python -c "from workflow.voice_utils import list_voices; list_voices()"

# Показать только женские голоса
python -c "from workflow.voice_utils import list_voices; list_voices(filter_gender='female')"
```

### Пример 4: Использование в generate_speech.py

```bash
# С выбором голоса по имени
python generate_speech.py --text "Привет!" --voice-name Sarah

# С выбором голоса по ID
python generate_speech.py --text "Привет!" --voice-id EXAVITQu4vr4xnSDxMaL
```

---

## 🔍 Популярные голоса

### Женские голоса

- **Sarah** (`EXAVITQu4vr4xnSDxMaL`) - Молодая женщина с уверенным и теплым голосом, профессиональный тон
- **Laura** (`FGY2WhTYpPnrIDTdsKH5`) - Молодая женщина с солнечным энтузиазмом
- **Jessica** (`cgSgspJ2msm6clMCkdW9`) - Молодой и популярный игривый американский голос
- **Alice** (`Xb7hH8MSUJpSbSDYk0k2`) - Четкий и увлекательный британский акцент, подходит для e-learning
- **Matilda** (`XrExE9yKIg1WjnnlVkGX`) - Профессиональная женщина с приятным альтовым тембром
- **Lily** (`pFZP5JQG7iQjIQuC4Bku`) - Бархатный британский женский голос для новостей и повествования

### Мужские голоса

- **Clyde** (`2EiwWnXFnvU5JabPnv8n`) - Отлично подходит для персонажей
- **Roger** (`CwhRBWXzGAHq8TQ4Fs17`) - Легкий и идеальный для неформальных разговоров
- **Charlie** (`IKne3meq5aSn9XLyUdCD`) - Молодой австралиец с уверенным и энергичным голосом
- **George** (`JBFqnCBsd6RMkjVDRZzb`) - Теплый резонанс, мгновенно захватывает слушателей
- **Daniel** (`onwK4e9ZLuTAKqWW03F9`) - Сильный голос для профессиональных трансляций и новостей
- **Eric** (`cjVigY5qzO86Huf0OWal`) - Плавный тенор мужчины 40+ лет, идеален для агентских задач

### Нейтральные голоса

- **River** (`SAz9YHcvj6GT2YYXdXww`) - Расслабленный нейтральный голос для повествований и разговоров

---

## ⚙️ Технические детали

### Формат данных

**JSON структура:**
- Массив объектов
- Каждый объект представляет один голос
- Все поля строковые, кроме `file_size` (число)

**CSV структура:**
- Заголовки в первой строке
- Кодировка: UTF-8
- Разделитель: запятая

### Пути к файлам

Все пути относительно корня проекта `3_scripts/`:

```python
# В коде
script_dir = Path(__file__).resolve().parent.parent
csv_path = script_dir / "eleven_labs" / "voice_library.csv"
json_path = script_dir / "eleven_labs" / "voice_library.json"
```

### Обработка ошибок

- Если JSON недоступен → используется CSV
- Если CSV недоступен → возвращается пустой список
- Ошибки парсинга логируются, но не прерывают выполнение

---

## 📝 Примечания

1. **Кодировка:** Все файлы должны быть в UTF-8 для корректной работы с русскими именами
2. **Синхронизация:** JSON и CSV должны содержать одинаковые данные (JSON - приоритетный)
3. **Примеры:** MP3 файлы не обязательны для работы, но полезны для выбора голоса
4. **Обновление:** Рекомендуется периодически обновлять библиотеку через API

---

## 🔗 Связанные файлы

- `workflow/voice_utils.py` - модуль для работы с библиотекой голосов
- `download_russian_voices.py` - скрипт для обновления библиотеки
- `core/generate_audio.py` - модуль генерации аудио с использованием голосов
- `generate_speech.py` - скрипт генерации речи с выбором голоса
- `workflow/main.py` - основной workflow с поддержкой выбора голоса

---

**Версия документа:** 1.0  
**Дата обновления:** 2024

