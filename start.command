#!/bin/bash
cd "$(dirname "$0")"
REPO="${REPO_URL:-https://github.com/DiasAbdulll/student-grade-predictor-.git}"

echo "== 1/2  GitHub-қа жүктеу =="
if command -v git >/dev/null; then
  [ -d .git ] || git init -q
  git branch -M main 2>/dev/null
  git config user.name  >/dev/null || git config user.name "DiasAbdulll"
  git config user.email >/dev/null || git config user.email "DiasAbdulll@users.noreply.github.com"
  git remote remove origin 2>/dev/null
  git remote add origin "$REPO"
  git add -A
  git commit -q -m "Auto update $(date '+%F %T')" 2>/dev/null
  git pull -q --rebase -X theirs --allow-unrelated-histories origin main >/dev/null 2>&1 || git rebase --abort >/dev/null 2>&1
  if git push -u origin main; then echo "[GitHub] Дайын: барлық файл жүктелді."
  else echo "[GitHub] Жүктелмеді. Интернетті, GitHub-қа кіруді және репозиторий атын тексеріңіз."; fi
else
  echo "[GitHub] Git орнатылмаған, жүктеу өткізілді."
fi

echo "== 2/2  Бағдарламаны іске қосу =="
if command -v python3 >/dev/null; then python3 src/server.py
else echo "Python 3 орнатыңыз: https://www.python.org/downloads/"; read -p "Enter..."; fi
