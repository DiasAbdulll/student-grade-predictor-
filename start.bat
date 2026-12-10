@echo off
chcp 65001 >nul
title Студент бағасын болжау жүйесі
cd /d "%~dp0"
set "REPO=https://github.com/DiasAbdulll/student-grade-predictor-.git"

echo ==================================================
echo  1/2  GitHub-қа жүктеу
echo ==================================================
where git >nul 2>nul
if errorlevel 1 goto nogit

if not exist ".git" git init -q
git branch -M main >nul 2>nul
git config user.name >nul 2>nul || git config user.name "DiasAbdulll"
git config user.email >nul 2>nul || git config user.email "DiasAbdulll@users.noreply.github.com"
git remote remove origin >nul 2>nul
git remote add origin %REPO%
git add -A
git commit -q -m "Auto update %date% %time%" >nul 2>nul
git pull -q --rebase -X theirs --allow-unrelated-histories origin main >nul 2>nul
if errorlevel 1 git rebase --abort >nul 2>nul
git push -u origin main
if errorlevel 1 goto pushfail
echo [GitHub] Дайын: барлық файл GitHub-қа жүктелді.
goto run

:nogit
echo [GitHub] Git орнатылмаған, жүктеу өткізілді. Орнату: https://git-scm.com/downloads
goto run

:pushfail
echo [GitHub] Жүктелмеді. Интернетті, GitHub-қа кіруді және репозиторий атын тексеріңіз.
goto run

:run
echo.
echo ==================================================
echo  2/2  Бағдарламаны іске қосу
echo ==================================================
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
