@echo off
echo ==========================================
echo   OASIS - Starting Frontend (React)
echo ==========================================
echo.

cd /d "%~dp0"

echo [1/2] Installing packages (first time only)...
npm install

echo [2/2] Starting OASIS Frontend on http://localhost:5173
echo.
echo Leave this window OPEN while using OASIS!
echo Your browser will open automatically.
echo Press CTRL+C to stop the server.
echo.
npm run dev -- --open

pause
