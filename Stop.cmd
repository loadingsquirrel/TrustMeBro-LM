@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -Command "$target=(Resolve-Path '.\server.py').Path; $python=(Resolve-Path '.\.venv\Scripts\python.exe').Path; $items=Get-CimInstance Win32_Process -Filter 'Name=''python.exe''' | Where-Object {($_.CommandLine -replace [char]34,'') -eq ($python+' -X utf8 '+$target)}; foreach ($item in $items) {Stop-Process -Id $item.ProcessId -ErrorAction SilentlyContinue}"
if errorlevel 1 pause
