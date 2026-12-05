@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Stopping Spotify Mini Bar...
:: wmic was removed from recent Windows 11 builds, so use PowerShell/CIM to find the bar by its script name
powershell -NoProfile -ExecutionPolicy Bypass -Command "Get-CimInstance Win32_Process -Filter \"Name like 'python%%'\" | Where-Object { $_.CommandLine -match 'spotify_bar\.py|playlist_helper\.py' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
echo [OK] Spotify Mini Bar stopped.
timeout /t 1 >nul
exit
