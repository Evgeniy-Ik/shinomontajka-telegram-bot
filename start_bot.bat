@echo off
cd /d "%~dp0"
echo Starting Ivan Stepanych bot...
echo Press Ctrl+C to stop.
echo.
py -m bot.main
if %errorlevel% neq 0 (
  echo.
  echo py failed, trying python...
  python -m bot.main
)
echo.
echo Bot stopped.
pause
