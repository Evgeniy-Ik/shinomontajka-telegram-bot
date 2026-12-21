@echo off
cd /d "%~dp0"
if not exist logs mkdir logs
echo Starting bot in background...
wscript.exe "%~dp0run_bot_background.vbs"
echo Bot background launch requested.
echo Check logs\bot.log or logs\bot_stdout.log
pause
