@echo off
echo 启动Vue前端服务器 - 端口3000
echo ================================

echo 检查Node.js版本...
node --version
echo.

echo 检查npm版本...
npm --version
echo.

echo 安装依赖...
npm install
echo.

echo 启动开发服务器...
npx vite --port 3000 --host 0.0.0.0

pause
