@echo off
echo ========================================
echo 航天风险管理系统 - Vue前端启动脚本
echo ========================================
echo.
echo 请选择要启动的服务：
echo 1. Vue.js 前端 (端口 5173) - 推荐
echo 2. React 前端 (端口 3001)
echo 3. FastAPI 后端 (端口 8001)
echo 4. 启动完整系统 (Vue + 后端)
echo 0. 退出
echo.
set /p choice=请输入选择 (0-4):

if "%choice%"=="1" goto vue
if "%choice%"=="2" goto react
if "%choice%"=="3" goto backend
if "%choice%"=="4" goto all
if "%choice%"=="0" goto exit
goto invalid

:vue
echo 启动Vue.js前端...
start cmd /k "cd frontend/vue && npm install && npm run dev"
goto end

:react
echo 启动React前端...
start cmd /k "cd frontend/react && npm install && npm run dev"
goto end

:backend
echo 启动FastAPI后端...
start cmd /k "python -m uvicorn backend.main:app --host 0.0.0.0 --port 8001 --reload"
goto end

:all
echo 启动完整系统 (Vue + 后端)...
echo 正在启动FastAPI后端...
start cmd /k "python -m uvicorn backend.main:app --host 0.0.0.0 --port 8001 --reload"
timeout /t 3 /nobreak >nul
echo 正在启动Vue.js前端...
start cmd /k "cd frontend/vue && npm install && npm run dev"
echo.
echo 完整系统已启动！
echo - FastAPI后端: http://localhost:8001
echo - Vue.js前端: http://localhost:5173 (主界面)
echo.
echo 请在浏览器中访问: http://localhost:5173
goto end

:invalid
echo 无效选择，请重新运行脚本。
goto end

:exit
echo 退出脚本。
goto end

:end
echo.
echo 按任意键退出...
pause >nul
