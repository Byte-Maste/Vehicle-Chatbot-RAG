@echo off
setlocal

echo ===================================================
echo      Vehicle Support Chatbot - Setup & Run
echo ===================================================

REM 1. Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed. Please install Python 3.8+ and try again.
    pause
    exit /b
)

REM 2. Check for Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js is not installed. Please install Node.js from https://nodejs.org/
    pause
    exit /b
)

REM 3. Setup Python Virtual Environment
if not exist "venv" (
    echo [INFO] Creating Python virtual environment...
    python -m venv venv
)
call venv\Scripts\activate

echo [INFO] Installing Python dependencies...
pip install -r requirements.txt

REM 4. Check/Create .env file
if not exist ".env" (
    echo [WARNING] .env file not found!
    echo [INFO] Creating a template .env file...
    echo VOYAGE_API_KEY=your_key_here > .env
    echo [IMPORTANT] Please edit the .env file with your actual API Keys before running the bot.
    notepad .env
    pause
)

REM 5. Prepare Data & Embeddings (First Run Checks)
if not exist "embeddings.pkl" (
    echo [INFO] Generating embeddings...
    python prepare_data.py
    python generate_embeddings.py
)

REM 6. Setup Frontend
cd frontend
if not exist "node_modules" (
    echo [INFO] Installing Frontend dependencies...
    call npm install
)

echo.
echo ===================================================
echo [SUCCESS] Setup Complete!
echo Starting Backend and Frontend...
echo ===================================================
echo.

REM Start Backend in a new window
start "Chatbot Backend" cmd /k "cd .. & venv\Scripts\activate & python api.py"

REM Start Frontend in a new window
start "Chatbot Frontend" cmd /k "npm run dev"

REM Open Browser (Give servers a moment to start)
timeout /t 5
start http://localhost:5173

echo.
echo Both servers are running. Close the terminal windows to stop them.
echo.
pause
