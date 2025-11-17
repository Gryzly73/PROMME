# 🎯 Быстрая инструкция: Git в Cursor

## ✅ Ваши текущие настройки Git

- **Имя**: `MaksimMedvedev`
- **Email**: `gryzly2609@gmail.com`

Настройки уже установлены! ✅

---

## 🔍 Где проверить/настроить Git в Cursor

### Способ 1: Терминал (Самый быстрый) ⚡

1. **Откройте терминал:**
   - Нажмите `Ctrl + ~` (тильда)
   - Или: `View → Terminal`

2. **Проверьте настройки:**
   ```bash
   git config user.name
   git config user.email
   ```

3. **Измените настройки (если нужно):**
   ```bash
   # Для этого проекта
   git config user.name "Ваше Имя"
   git config user.email "your.email@example.com"
   
   # Для всех проектов (глобально)
   git config --global user.name "Ваше Имя"
   git config --global user.email "your.email@example.com"
   ```

---

### Способ 2: Source Control панель (Визуально) 👁️

1. **Откройте Source Control:**
   - Нажмите `Ctrl + Shift + G`
   - Или кликните на иконку Git в левой панели (ветка 🌿)
   - Или: `View → Source Control`

2. **Что вы увидите:**
   - Список измененных файлов
   - Кнопки для коммита, push, pull
   - Статус репозитория

3. **Создать коммит:**
   - Введите сообщение в поле сверху
   - Нажмите `✓` (галочка) или `Ctrl + Enter`

---

### Способ 3: Command Palette (Быстрые команды) ⌨️

1. **Откройте Command Palette:**
   - Нажмите `Ctrl + Shift + P`

2. **Полезные команды Git:**
   - `Git: Show Git Output` - показать вывод Git
   - `Git: Show Git Log` - история коммитов
   - `Git: Stage All Changes` - добавить все файлы
   - `Git: Commit` - создать коммит
   - `Git: Push` - отправить на сервер
   - `Git: Pull` - получить изменения

---

### Способ 4: Settings (Настройки) ⚙️

1. **Откройте настройки:**
   - Нажмите `Ctrl + ,` (запятая)
   - Или: `File → Preferences → Settings`

2. **Найдите настройки Git:**
   - В поиске введите: `git`
   - Основные настройки:
     - ✅ `git.enabled` - включить Git
     - 🔄 `git.autofetch` - автоматическая синхронизация
     - ⚠️ `git.confirmSync` - подтверждение перед push

---

## 📋 Быстрая проверка

Выполните в терминале (`Ctrl + ~`):

```bash
# Проверить все настройки
git config --list

# Проверить только имя и email
git config user.name
git config user.email

# Проверить статус репозитория
git status
```

---

## 🎯 Проверка безопасности перед коммитом

**ВАЖНО:** Перед коммитом проверьте, что секретные файлы игнорируются:

```bash
git status
```

**НЕ должно быть в списке:**
- ❌ `креды.txt`
- ❌ `config/.env`
- ❌ `venv/`
- ❌ `*.mp4`, `*.mp3`

Если видите эти файлы - проверьте `.gitignore`!

---

## 💡 Полезные горячие клавиши

| Действие | Горячая клавиша |
|----------|----------------|
| Открыть терминал | `Ctrl + ~` |
| Source Control | `Ctrl + Shift + G` |
| Command Palette | `Ctrl + Shift + P` |
| Настройки | `Ctrl + ,` |
| Создать коммит | `Ctrl + Enter` (в Source Control) |

---

## 🔧 Изменить настройки Git

### Для текущего проекта:
```bash
git config user.name "Новое Имя"
git config user.email "new.email@example.com"
```

### Для всех проектов:
```bash
git config --global user.name "Новое Имя"
git config --global user.email "new.email@example.com"
```

---

## ✅ Готово!

Ваши настройки Git уже настроены правильно. Можете начинать работу!

**Следующие шаги:**
1. Проверьте статус: `git status`
2. Добавьте файлы: `git add .`
3. Создайте коммит: `git commit -m "Initial commit"`

