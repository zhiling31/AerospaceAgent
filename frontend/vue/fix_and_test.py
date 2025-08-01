#!/usr/bin/env python3
"""
修复并测试Vue前端
"""

import subprocess
import time
import requests
import os
import sys

def run_command(cmd, cwd=None):
    """运行命令并返回结果"""
    try:
        result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=30)
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "命令超时"

def check_port(port):
    """检查端口是否可访问"""
    try:
        response = requests.get(f"http://localhost:{port}", timeout=5)
        return True, response.status_code, response.text[:200]
    except requests.exceptions.RequestException as e:
        return False, 0, str(e)

def main():
    print("=" * 60)
    print("🔧 Vue前端修复和测试脚本")
    print("=" * 60)
    
    vue_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"📍 工作目录: {vue_dir}")
    
    # 1. 检查文件结构
    print("\n🔍 检查文件结构...")
    required_files = [
        "package.json",
        "vite.config.js", 
        "src/main.js",
        "src/SimpleApp.vue",
        "index.html"
    ]
    
    for file in required_files:
        if os.path.exists(os.path.join(vue_dir, file)):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} 缺失")
    
    # 2. 安装依赖
    print("\n📦 检查并安装依赖...")
    if not os.path.exists(os.path.join(vue_dir, "node_modules")):
        print("正在安装依赖...")
        success, stdout, stderr = run_command("npm install", vue_dir)
        if success:
            print("✅ 依赖安装成功")
        else:
            print(f"❌ 依赖安装失败: {stderr}")
            return
    else:
        print("✅ 依赖已存在")
    
    # 3. 检查端口3001
    print("\n🔍 检查端口3001状态...")
    port_accessible, status_code, content = check_port(3001)
    
    if port_accessible:
        print(f"✅ 端口3001可访问，状态码: {status_code}")
        if status_code == 200:
            print("🎉 Vue前端正常运行！")
            print(f"🌐 访问地址: http://localhost:3001")
            return
        else:
            print(f"⚠️ 端口3001返回状态码: {status_code}")
    else:
        print("❌ 端口3001不可访问")
    
    # 4. 启动开发服务器
    print("\n🚀 启动Vue开发服务器...")
    print("命令: npm run serve")
    print("端口: 3001")
    print("请在浏览器中访问: http://localhost:3001")
    print("\n注意: 服务器启动可能需要1-2分钟，请耐心等待...")
    
    # 启动服务器（非阻塞）
    try:
        process = subprocess.Popen(
            ["npm", "run", "serve"], 
            cwd=vue_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        print(f"✅ 服务器进程已启动，PID: {process.pid}")
        
        # 等待服务器启动
        print("⏳ 等待服务器启动...")
        for i in range(60):  # 等待最多60秒
            time.sleep(1)
            port_accessible, status_code, content = check_port(3001)
            if port_accessible and status_code == 200:
                print(f"\n🎉 Vue前端启动成功！")
                print(f"🌐 访问地址: http://localhost:3001")
                print(f"⏱️ 启动耗时: {i+1}秒")
                return
            elif i % 10 == 0:
                print(f"⏳ 等待中... ({i+1}/60秒)")
        
        print("\n⚠️ 服务器启动超时，但进程仍在运行")
        print("请手动检查 http://localhost:3001")
        
    except Exception as e:
        print(f"❌ 启动服务器失败: {e}")

if __name__ == "__main__":
    main()
