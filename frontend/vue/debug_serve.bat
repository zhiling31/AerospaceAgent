@echo off
echo ========================================
echo Vue前端调试启动脚本
echo ========================================
echo.

echo 当前目录: %CD%
echo.

echo 检查文件结构...
if exist "package.json" (
    echo package.json 存在
) else (
    echo package.json 不存在
    pause
    exit /b 1
)

if exist "vite.config.js" (
    echo vite.config.js 存在
) else (
    echo vite.config.js 不存在
    pause
    exit /b 1
)

if exist "src\main.js" (
    echo src\main.js 存在
) else (
    echo src\main.js 不存在
    pause
    exit /b 1
)

if exist "node_modules" (
    echo node_modules 存在
) else (
    echo node_modules 不存在，正在安装依赖...
    npm install
)
echo.

echo 检查端口3000是否被占用...
netstat -an | findstr :3000
if %ERRORLEVEL% equ 0 (
    echo 端口3000可能被占用
) else (
    echo 端口3000可用
)
echo.

echo 启动Vite开发服务器...
echo 端口: 3000
echo 访问地址: http://localhost:3000
echo.
echo 详细输出模式启动...
echo ========================================
echo.

npx vite --port 3000 --host 0.0.0.0 --debug --logLevel info

echo.
echo 服务器已停止
pause
