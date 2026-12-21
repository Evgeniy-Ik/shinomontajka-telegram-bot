Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
baseDir = fso.GetParentFolderName(WScript.ScriptFullName)
cmd = "cmd /c cd /d """ & baseDir & """ && py -m bot.main >> """ & baseDir & "\logs\bot_stdout.log"" 2>&1"
WshShell.Run cmd, 0, False
