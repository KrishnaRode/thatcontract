@echo off
REM ─────────────────────────────────────────────────────────────
REM  ThatContract — one-command launcher (Windows)
REM  Backend  -> http://localhost:8000  (FastAPI)
REM  Frontend -> http://localhost:3000  (Next.js)
REM ─────────────────────────────────────────────────────────────
setlocal
cd /d "%~dp0"

echo ThatContract - Understand before you sign.
echo.

where node >nul 2>nul || (echo [X] Node.js is not installed - https://nodejs.org & exit /b 1)
where python >nul 2>nul || (echo [X] Python is not installed - https://www.python.org & exit /b 1)
where ollama >nul 2>nul || (echo [X] Ollama is not installed - https://ollama.com/download & exit /b 1)

REM Start Ollama (ignore error if already running)
start "" /b ollama serve >nul 2>nul
timeout /t 3 >nul

REM Backend
echo Setting up backend...
pushd backend
if not exist .venv ( python -m venv .venv )
call .venv\Scripts\activate.bat
python -m pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
echo Starting backend on http://localhost:8000 ...
start "ThatContract Backend" cmd /c "call .venv\Scripts\activate.bat && uvicorn app.main:app --host 127.0.0.1 --port 8000"
popd

REM Frontend
echo Setting up frontend...
pushd frontend
if not exist node_modules ( call npm install )
set NEXT_PUBLIC_API_BASE=http://localhost:8000
echo Starting frontend on http://localhost:3000 ...
start "ThatContract Frontend" cmd /c "npm run dev"
popd

echo.
echo ThatContract is starting -> http://localhost:3000
echo Two terminal windows opened (backend + frontend). Close them to stop.
endlocal
