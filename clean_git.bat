@echo off
REM Скрипт для очистки и пересоздания Git репозитория для PROMME
REM Удаляет старый .git и создает новый чистый репозиторий

echo ========================================
echo Очистка Git репозитория для PROMME
echo ========================================
echo.
echo ВНИМАНИЕ: Это удалит всю историю Git!
echo.
pause

echo.
echo [1/3] Удаление старого репозитория...
if exist .git (
    rmdir /s /q .git
    echo OK: Старый репозиторий удален
) else (
    echo INFO: Репозиторий не найден (возможно уже удален)
)

echo.
echo [2/3] Создание нового чистого репозитория...
git init
if errorlevel 1 (
    echo ERROR: Не удалось инициализировать Git
    echo Проверьте, что Git установлен
    pause
    exit /b 1
)
echo OK: Новый репозиторий создан

echo.
echo [3/3] Проверка статуса...
git status

echo.
echo ========================================
echo Готово!
echo ========================================
echo.
echo Следующие шаги:
echo 1. Проверьте, что секретные файлы НЕ в списке
echo 2. Добавьте файлы: git add .
echo 3. Создайте коммит: git commit -m "Initial commit"
echo.
echo ВАЖНО: Убедитесь, что НЕ видите в git status:
echo   - креды.txt
echo   - config/.env
echo   - venv/
echo.

pause

