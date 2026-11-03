# MTRX Animation Studio - FFmpeg Setup Script for Windows 11
Write-Host "Checking FFmpeg status..." -ForegroundColor Cyan

$ffmpegExists = Get-Command ffmpeg -ErrorAction SilentlyContinue
if ($ffmpegExists) {
    Write-Host "FFmpeg is already installed and in PATH: $($ffmpegExists.Source)" -ForegroundColor Green
    ffmpeg -version | Select-Object -First 1
    exit 0
}

Write-Host "FFmpeg not detected in PATH. Attempting installation via winget..." -ForegroundColor Yellow
try {
    winget install --id Gyan.FFmpeg --accept-package-agreements --accept-source-agreements --silent
    Write-Host "FFmpeg installation completed. Please restart your PowerShell session or refresh PATH." -ForegroundColor Green
} catch {
    Write-Host "Winget installation failed. You can manually download ffmpeg from https://www.gyan.dev/ffmpeg/builds/ and place it in your PATH." -ForegroundColor Red
}
