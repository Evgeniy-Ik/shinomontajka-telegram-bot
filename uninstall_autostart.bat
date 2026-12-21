@echo off
echo Removing autostart task for ShinKa bot...
schtasks /Delete /TN "ShinKaBot" /F
echo.
pause
