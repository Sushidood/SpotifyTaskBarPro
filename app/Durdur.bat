@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Stopping Spotify Mini Bar...
taskkill /F /IM pythonw.exe /FI "WINDOWTITLE eq SpotifyMiniBar*" 2>nul
wmic process where "commandline like '%%spotify_bar.py%%'" delete 2>nul
echo [✓] Spotify Mini Bar stopped.
timeout /t 1 >nul
exit
