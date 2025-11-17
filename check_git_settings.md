# Как проверить и настроить Git в Cursor

## ✅ Текущие настройки Git

Ваши текущие настройки:
- **Имя**: MaksimMedvedev
- **Email**: gryzly2609@gmail.com

## 🔍 Способы проверки/настройки Git в Cursor

### 1. Через встроенный терминал (Рекомендуется)

**Открыть терминал:**
- `Ctrl + ~` (тильда)
- Или меню: `View → Terminal`

**Проверить настройки:**
```bash
# Проверить имя
git config user.name

# Проверить email
git config user.email

# Показать все настройки
git config --list

# Показать настройки с указанием источника
git config --list --show-origin
```

**Изменить настройки (для этого проекта):**
```bash
git config user.name "Ваше Имя"
git config user.email "your.email@example.com"
```

**Изменить настройки (глобально для всех проектов):**
```bash
git config --global user.name "Ваше Имя"
git config --global user.email "your.email@example.com"
```

### 2. Через Source Control панель

1. **Открыть Source Control:**
   - `Ctrl + Shift + G`
   - Или иконка Git в левой панели (ветка)
   - Или меню: `View → Source Control`

2. **Проверить статус репозитория:**
   - В панели Source Control видно количество изменений
   - Можно увидеть, какие файлы изменены

3. **Настройки Git в Cursor:**
   - `Ctrl + ,` (открыть Settings)
   - Поиск: "git"
   - Основные настройки:
     - `git.enabled` - включить/выключить Git
     - `git.path` - путь к исполняемому файлу Git
     - `git.autofetch` - автоматическая загрузка изменений

### 3. Через Command Palette

1. **Открыть Command Palette:**
   - `Ctrl + Shift + P` (Windows/Linux)
   - `Cmd + Shift + P` (Mac)

2. **Полезные команды:**
   - `Git: Show Git Output` - показать вывод Git
   - `Git: Show Git Log` - показать историю коммитов
   - `Git: Stage All Changes` - добавить все изменения
   - `Git: Commit` - создать коммит
   - `Git: Push` - отправить на сервер
   - `Git: Pull` - получить изменения

### 4. Через Settings (Настройки)

**Открыть настройки:**
- `Ctrl + ,` (запятая)
- Или меню: `File → Preferences → Settings`

**Найти настройки Git:**
- В поиске введите: `git`
- Основные настройки:
  - `git.enabled` - включить Git
  - `git.path` - путь к Git (обычно автоматически)
  - `git.autofetch` - автоматическая синхронизация
  - `git.confirmSync` - подтверждение перед push/pull
  - `git.enableSmartCommit` - умный коммит

### 5. Через файл настроек (settings.json)

1. Откройте Command Palette: `Ctrl + Shift + P`
2. Введите: `Preferences: Open User Settings (JSON)`
3. Добавьте настройки Git:

```json
{
  "git.enabled": true,
  "git.autofetch": true,
  "git.confirmSync": false,
  "git.enableSmartCommit": true,
  "git.path": "C:\\Program Files\\Git\\bin\\git.exe"
}
```

## 📋 Быстрая проверка настроек

Выполните в терминале Cursor:

```bash
# Проверить все настройки Git
git config --list

# Проверить только пользовательские настройки
git config --global --list

# Проверить настройки для текущего проекта
git config --local --list
```

## 🔧 Изменить настройки

### Для текущего проекта:
```bash
git config user.name "Новое Имя"
git config user.email "new.email@example.com"
```

### Для всех проектов (глобально):
```bash
git config --global user.name "Новое Имя"
git config --global user.email "new.email@example.com"
```

## 🎯 Проверка работы Git в Cursor

1. **Проверить, что Git инициализирован:**
   ```bash
   git status
   ```

2. **Проверить, что файлы игнорируются:**
   ```bash
   git status
   # Убедитесь, что НЕ видите:
   # - креды.txt
   # - config/.env
   # - venv/
   ```

3. **Проверить через Source Control панель:**
   - `Ctrl + Shift + G`
   - Должны видеть список измененных файлов
   - Секретные файлы НЕ должны отображаться

## 💡 Полезные команды для работы с Git в Cursor

```bash
# Инициализировать репозиторий (если еще не сделано)
git init

# Проверить статус
git status

# Добавить все файлы
git add .

# Создать коммит
git commit -m "Описание изменений"

# Показать историю
git log --oneline

# Проверить настройки
git config --list
```

## ⚠️ Важно

- Настройки Git хранятся в:
  - **Глобально**: `C:\Users\Asus\.gitconfig`
  - **Для проекта**: `.git/config` (в папке проекта)
  
- Если нужно изменить настройки для конкретного проекта, используйте `git config` без `--global`

- Всегда проверяйте, что секретные файлы (`.env`, `креды.txt`) игнорируются перед коммитом!

