# MTRX Animation Studio - Local Development Launcher
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "       MTRX ANIMATION STUDIO - DEVELOPMENT LAUNCHER       " -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

$root = Split-Path -Parent $PSScriptRoot
$backendDir = Join-Path $root "backend"
$frontendDir = Join-Path $root "frontend"

Write-Host "1. Starting Backend API on http://127.0.0.1:8000..." -ForegroundColor Green
Start-Process -FilePath "$backendDir/venv/Scripts/uvicorn.exe" -ArgumentList "app.main:app --host 127.0.0.1 --port 8000 --reload" -WorkingDirectory $backendDir

Write-Host "2. Starting Background Job Worker (app.worker)..." -ForegroundColor Green
Start-Process -FilePath "$backendDir/venv/Scripts/python.exe" -ArgumentList "-m app.worker" -WorkingDirectory $backendDir

Write-Host "3. Starting Frontend Dev Server on http://localhost:5173..." -ForegroundColor Green
Start-Process -FilePath "npm.cmd" -ArgumentList "run dev" -WorkingDirectory $frontendDir

Write-Host "All studio services launched." -ForegroundColor Cyan
