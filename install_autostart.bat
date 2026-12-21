@echo off
cd /d "%~dp0"
echo Installing autostart task for ShinKa bot...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$task='ShinKaBot';" ^
  "$script=Join-Path '%~dp0' 'run_bot_background.vbs';" ^
  "schtasks /Create /TN $task /TR ('wscript.exe \"\"' + $script + '\"\"') /SC ONLOGON /RL LIMITED /F | Out-Host;" ^
  "Write-Host 'Autostart task installed: ShinKaBot';"
echo.
pause
