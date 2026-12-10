#!/bin/bash
cd "$(dirname "$0")"
if command -v python3 >/dev/null; then python3 src/server.py
else echo "Python 3 орнатыңыз: https://www.python.org/downloads/"; read -p "Enter..."; fi
