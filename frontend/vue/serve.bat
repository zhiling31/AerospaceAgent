@echo off
echo ========================================
echo 🚀 Vue前端服务器启动脚本
echo ========================================
echo.

echo 📍 当前目录: %CD%
echo.

echo 🔍 检查Node.js环境...
node --version
if %ERRORLEVEL% neq 0 (
    echo ❌ Node.js未安装或不在PATH中
    pause
    exit /b 1
)
echo.

echo 🔍 检查npm环境...
npm --version
if %ERRORLEVEL% neq 0 (
    echo ❌ npm未安装或不在PATH中
    pause
    exit /b 1
)
echo.

echo 📦 检查依赖...
if not exist "node_modules" (
    echo 📥 安装依赖...
    npm install
    if %ERRORLEVEL% neq 0 (
        echo ❌ 依赖安装失败
        pause
        exit /b 1
    )
) else (
    echo ✅ 依赖已存在
)
echo.

echo 🌐 启动Vue开发服务器...
echo 📍 端口: 3000
echo 🔗 访问地址: http://localhost:3000
echo.
echo 按 Ctrl+C 停止服务器
echo ========================================
echo.

npx vite --port 3000 --host 0.0.0.0

echo.
echo 服务器已停止
pause
