@echo off
chcp 65001 >nul
title Студент бағасын болжау жүйесі
cd /d "%~dp0"

where py >nul 2>nul
if %errorlevel%==0 ( py -3 src\server.py & goto end )
where python >nul 2>nul
if %errorlevel%==0 ( python src\server.py & goto end )

echo.
echo Python табылмады! Python 3 орнатыңыз: https://www.python.org/downloads/
echo Орнату кезінде "Add Python to PATH" белгісін қойыңыз.
start https://www.python.org/downloads/
:end
pause
