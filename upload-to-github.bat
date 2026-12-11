@echo off
chcp 65001 >nul
cd /d "%~dp0"
git --version >nul 2>nul || (echo Git орнатыңыз: https://git-scm.com/downloads & pause & exit /b)
if not exist .git (git init & git branch -M main)
git add .
git commit -m "Student grade predictor"
git remote remove origin >nul 2>nul
git remote add origin https://github.com/DiasAbdulll/student-grade-predictor.git
git push -u origin main
pause
