@echo off
echo Starting Vue frontend on port 3001...
echo URL: http://localhost:3001
echo.

cd /d "%~dp0"
npx vite --port 3001 --host 0.0.0.0 --open

pause
