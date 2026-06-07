# Быстрый старт для разработки (без Docker)
# Запускает backend и frontend параллельно

$root = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "==> Копируем .env.example -> .env (если не существует)" -ForegroundColor Cyan
if (-not (Test-Path "$root\.env")) {
    Copy-Item "$root\.env.example" "$root\.env"
    Write-Host "    Создан .env — задайте LLM_PROVIDER и API-ключи!" -ForegroundColor Yellow
}

Write-Host "`n==> Устанавливаем зависимости backend..." -ForegroundColor Cyan
Set-Location "$root\backend"
pip install -r requirements.txt --quiet

Write-Host "`n==> Устанавливаем зависимости frontend..." -ForegroundColor Cyan
Set-Location "$root\frontend"
npm install --silent

Write-Host "`n==> Запуск backend (порт 8000)..." -ForegroundColor Green
$backend = Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\backend'; uvicorn app.main:app --reload --host 0.0.0.0 --port 8000" -PassThru

Write-Host "==> Запуск frontend (порт 5173)..." -ForegroundColor Green
$frontend = Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\frontend'; npm run dev" -PassThru

Write-Host "`n Приложение запущено:" -ForegroundColor Cyan
Write-Host "  Frontend: http://localhost:5173"
Write-Host "  Backend API: http://localhost:8000"
Write-Host "  Документация: http://localhost:8000/docs"
Write-Host "`nНажмите Ctrl+C для остановки (или закройте окна терминалов)"
