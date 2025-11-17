# Очистка и создание нового Git репозитория для PROMME

## Проблема
В проекте есть Git репозиторий с файлами из другого проекта. Нужно создать чистый репозиторий только для PROMME.

## Решение: Полная очистка и пересоздание

### Вариант 1: Полная очистка (Рекомендуется) ⚡

**ВНИМАНИЕ:** Это удалит всю историю Git. Используйте только если хотите начать с нуля.

```bash
# 1. Удалить папку .git (вся история Git)
rmdir /s /q .git
# Или в PowerShell:
Remove-Item -Recurse -Force .git

# 2. Проверить, что .git удалена
dir .git
# Должна быть ошибка "не найдена"

# 3. Создать новый чистый репозиторий
git init

# 4. Проверить статус (должны видеть только файлы PROMME)
git status

# 5. Добавить файлы проекта
git add .

# 6. Проверить, что секретные файлы НЕ добавлены
git status
# Убедитесь, что НЕ видите: креды.txt, config/.env, venv/

# 7. Создать первый коммит
git commit -m "Initial commit: PROMME video generation project"
```

### Вариант 2: Через скрипт (Автоматически)

Создайте файл `clean_git.bat` и запустите его:

```batch
@echo off
echo Удаление старого Git репозитория...
if exist .git (
    rmdir /s /q .git
    echo Старый репозиторий удален.
) else (
    echo Репозиторий не найден.
)

echo.
echo Создание нового чистого репозитория...
git init

echo.
echo Проверка статуса...
git status

echo.
echo Готово! Теперь выполните:
echo   git add .
echo   git commit -m "Initial commit: PROMME project"
pause
```

---

## Пошаговая инструкция

### Шаг 1: Удалить старый репозиторий

**В терминале Cursor (`Ctrl + ~`):**

```bash
# Удалить папку .git
Remove-Item -Recurse -Force .git
```

Или вручную:
1. Закройте Cursor
2. Откройте проводник Windows
3. Включите "Показать скрытые файлы"
4. Удалите папку `.git` в корне проекта PROMME

### Шаг 2: Проверить, что удалено

```bash
# Должна быть ошибка "не найдена"
dir .git
```

### Шаг 3: Создать новый репозиторий

```bash
# Инициализировать новый репозиторий
git init

# Проверить статус
git status
```

### Шаг 4: Проверить файлы

Убедитесь, что в `git status` видны только файлы PROMME:
- ✅ `.gitignore`
- ✅ `3_scripts/`
- ✅ `README.md` файлы
- ✅ `init_git.bat`, `init_git.sh`
- ❌ НЕ должно быть: `креды.txt`, `config/.env`, `venv/`

### Шаг 5: Добавить файлы

```bash
# Добавить все файлы (с учетом .gitignore)
git add .

# Проверить, что добавилось
git status
```

### Шаг 6: Создать первый коммит

```bash
git commit -m "Initial commit: PROMME video generation project

- Core video generation scripts (ElevenLabs, HeyGen)
- Configuration templates
- Documentation and setup guides
- Environment setup scripts"
```

### Шаг 7: Проверить результат

```bash
# Посмотреть историю (должен быть 1 коммит)
git log --oneline

# Проверить статус (должно быть "nothing to commit")
git status
```

---

## Если нужно сохранить некоторые файлы из старого репозитория

Если в старом репозитории были важные файлы, которые нужно сохранить:

```bash
# 1. Создать резервную копию
xcopy /E /I . ..\PROMME_backup

# 2. Удалить .git
Remove-Item -Recurse -Force .git

# 3. Удалить ненужные файлы вручную
# (оставьте только файлы PROMME)

# 4. Создать новый репозиторий
git init
git add .
git commit -m "Initial commit: PROMME project"
```

---

## Проверка безопасности

Перед коммитом **ОБЯЗАТЕЛЬНО** проверьте:

```bash
git status
```

**НЕ должно быть:**
- ❌ `креды.txt`
- ❌ `config/.env`
- ❌ `venv/`
- ❌ `*.mp4`, `*.mp3`
- ❌ Файлы из других проектов

---

## Готово!

После выполнения этих шагов у вас будет:
- ✅ Чистый Git репозиторий
- ✅ Только файлы PROMME
- ✅ Правильно настроенный `.gitignore`
- ✅ Готовность к работе

---

## Если что-то пошло не так

Если случайно удалили нужные файлы:

1. Проверьте корзину Windows
2. Если есть резервная копия - восстановите
3. Если используете Cursor - проверьте Local History:
   - Правый клик на файл → `Local History`

---

## Следующие шаги

После создания чистого репозитория:

1. ✅ Проверьте `.gitignore` работает правильно
2. ✅ Создайте `.env` из `env.example` (локально, не коммитить!)
3. ✅ Настройте удаленный репозиторий (если нужно):
   ```bash
   git remote add origin https://github.com/yourusername/promme.git
   git push -u origin main
   ```

