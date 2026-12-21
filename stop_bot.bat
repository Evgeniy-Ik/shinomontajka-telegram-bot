@echo off
cd /d "%~dp0"
echo Stopping Ivan Stepanych bot...
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'python.*-m bot\.main' -or $_.CommandLine -match 'py\.exe.*-m bot\.main' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force; Write-Host ('Stopped PID ' + $_.ProcessId) }"
echo Done.
pause
