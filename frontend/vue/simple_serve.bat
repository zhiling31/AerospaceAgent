@echo off
echo Starting Vue frontend server...
echo Port: 3000
echo URL: http://localhost:3000
echo.

npx vite --port 3000 --host 0.0.0.0

pause
