@echo off
echo ==========================================
echo   OASIS Testing - Starting Backend
echo ==========================================
cd /d "%~dp0"
echo Installing packages...
pip install fastapi uvicorn[standard] sqlalchemy pydantic httpx
echo.
echo Starting backend on http://localhost:8000
echo Keep this window OPEN!
echo Press CTRL+C to stop.
echo.
uvicorn main:app --reload
pause
