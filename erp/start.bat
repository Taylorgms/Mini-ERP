@echo off

cd /d "%~dp0"

rem Primeira vez: comeca com o banco de exemplo
if not exist db.sqlite3 copy banco_exemplo.sqlite3 db.sqlite3 >nul

"..\.venv\Scripts\python.exe" manage.py runserver

pause
