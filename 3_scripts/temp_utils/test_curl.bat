@echo off
REM Тест API ElevenLabs через curl команду (Windows)
REM Эквивалент: curl -X GET "https://api.elevenlabs.io/v1/voices" -H "xi-api-key: ваш_ключ" -H "Accept: application/json"

echo ======================================================================
echo ТЕСТ API ELEVENLABS ЧЕРЕЗ CURL (Windows)
echo ======================================================================
echo.

REM Загружаем API ключ из .env файла
for /f "tokens=2 delims==" %%a in ('findstr /C:"ELEVENLABS_API_KEY" config\.env') do set API_KEY=%%a

if "%API_KEY%"=="" (
    echo ОШИБКА: ELEVENLABS_API_KEY не найден в config\.env
    echo Проверьте файл config\.env
    pause
    exit /b 1
)

echo Используемый API ключ: %API_KEY:~0,20%...%API_KEY:~-5%
echo.
echo Отправка запроса...
echo.

REM Выполняем curl запрос
curl -X GET "https://api.elevenlabs.io/v1/voices" ^
  -H "xi-api-key: %API_KEY%" ^
  -H "Accept: application/json"

echo.
echo.
echo ======================================================================
echo Тест завершен
echo ======================================================================
pause

