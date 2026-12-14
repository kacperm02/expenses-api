@echo off
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Tworze srodowisko .venv...
    py -m venv .venv || python -m venv .venv
    echo [2/3] Instaluje zaleznosci...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
)

echo [3/3] Migracje bazy...
".venv\Scripts\python.exe" -m alembic upgrade head

start "Expenses frontend :5500" ".venv\Scripts\python.exe" -m http.server 5500 --directory frontend
start "" http://127.0.0.1:5500

echo Backend: http://127.0.0.1:8000  ^|  Docs: http://127.0.0.1:8000/docs
".venv\Scripts\python.exe" -m uvicorn main:app --reload --port 8000
pause
