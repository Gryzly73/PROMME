# Тест API ElevenLabs через curl команду (PowerShell)
# Эквивалент: curl -X GET "https://api.elevenlabs.io/v1/voices" -H "xi-api-key: ваш_ключ" -H "Accept: application/json"

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "ТЕСТ API ELEVENLABS ЧЕРЕЗ CURL (PowerShell)" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

# Загружаем API ключ из .env файла
$envFile = Join-Path $PSScriptRoot "config\.env"
if (-not (Test-Path $envFile)) {
    Write-Host "ОШИБКА: Файл config\.env не найден" -ForegroundColor Red
    exit 1
}

$apiKey = $null
Get-Content $envFile | ForEach-Object {
    if ($_ -match '^ELEVENLABS_API_KEY=(.+)$') {
        $apiKey = $matches[1].Trim()
    }
}

if (-not $apiKey) {
    Write-Host "ОШИБКА: ELEVENLABS_API_KEY не найден в config\.env" -ForegroundColor Red
    exit 1
}

Write-Host "Используемый API ключ: $($apiKey.Substring(0, [Math]::Min(20, $apiKey.Length)))...$($apiKey.Substring($apiKey.Length - 5))" -ForegroundColor Yellow
Write-Host ""
Write-Host "Отправка запроса..." -ForegroundColor Green
Write-Host ""

# Выполняем curl запрос (в PowerShell curl - это алиас для Invoke-WebRequest)
try {
    $headers = @{
        "xi-api-key" = $apiKey
        "Accept" = "application/json"
    }
    
    $response = Invoke-WebRequest -Uri "https://api.elevenlabs.io/v1/voices" `
        -Method GET `
        -Headers $headers `
        -UseBasicParsing
    
    Write-Host "======================================================================" -ForegroundColor Green
    Write-Host "УСПЕХ! Status Code: $($response.StatusCode)" -ForegroundColor Green
    Write-Host "======================================================================" -ForegroundColor Green
    Write-Host ""
    
    # Парсим JSON ответ
    $data = $response.Content | ConvertFrom-Json
    $voices = $data.voices
    
    Write-Host "Получено голосов: $($voices.Count)" -ForegroundColor Cyan
    Write-Host ""
    
    if ($voices.Count -gt 0) {
        Write-Host "Первые 5 голосов:" -ForegroundColor Yellow
        Write-Host "----------------------------------------------------------------------" -ForegroundColor Gray
        for ($i = 0; $i -lt [Math]::Min(5, $voices.Count); $i++) {
            $voice = $voices[$i]
            Write-Host "$($i + 1). $($voice.name)" -ForegroundColor White
            Write-Host "   ID: $($voice.voice_id)" -ForegroundColor Gray
            Write-Host "   Category: $($voice.category)" -ForegroundColor Gray
            Write-Host ""
        }
    }
    
    # Сохраняем ответ в файл
    $outputDir = Join-Path $PSScriptRoot "test_output"
    if (-not (Test-Path $outputDir)) {
        New-Item -ItemType Directory -Path $outputDir | Out-Null
    }
    $outputFile = Join-Path $outputDir "voices_response.json"
    $response.Content | Out-File -FilePath $outputFile -Encoding UTF8
    Write-Host "Полный ответ сохранен в: $outputFile" -ForegroundColor Cyan
    
} catch {
    Write-Host "======================================================================" -ForegroundColor Red
    Write-Host "ОШИБКА!" -ForegroundColor Red
    Write-Host "======================================================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "Status Code: $($_.Exception.Response.StatusCode.value__)" -ForegroundColor Red
    Write-Host "Ошибка: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $responseBody = $reader.ReadToEnd()
        Write-Host "Ответ сервера:" -ForegroundColor Yellow
        Write-Host $responseBody.Substring(0, [Math]::Min(500, $responseBody.Length)) -ForegroundColor Gray
    }
}

Write-Host ""
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "Тест завершен" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan

