#!/usr/bin/env python3
"""
完整系统测试脚本
测试Vue前端和FastAPI后端的完整功能
"""

import requests
import time
import sys
import subprocess
import os

def test_backend():
    """测试FastAPI后端"""
    print("🔍 测试FastAPI后端...")
    
    try:
        # 测试系统概览
        response = requests.get("http://localhost:8001/overview", timeout=5)
        if response.status_code == 200:
            print("✅ 后端系统概览API正常")
        else:
            print(f"❌ 后端系统概览API错误: {response.status_code}")
            return False
            
        # 测试静态文件
        response = requests.get("http://localhost:8001/static/Rocket.png", timeout=5)
        if response.status_code == 200:
            print("✅ 后端静态文件服务正常")
        else:
            print(f"❌ 后端静态文件服务错误: {response.status_code}")
            return False
            
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"❌ 后端连接失败: {e}")
        return False

def test_frontend():
    """测试Vue前端"""
    print("🔍 测试Vue前端...")
    
    try:
        response = requests.get("http://localhost:3000", timeout=10)
        if response.status_code == 200:
            print("✅ Vue前端正常运行")
            return True
        else:
            print(f"❌ Vue前端错误: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Vue前端连接失败: {e}")
        return False

def check_ports():
    """检查端口状态"""
    print("🔍 检查端口状态...")
    
    import socket
    
    # 检查后端端口8001
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', 8001))
    sock.close()
    
    if result == 0:
        print("✅ 后端端口8001正在监听")
        backend_running = True
    else:
        print("❌ 后端端口8001未监听")
        backend_running = False
    
    # 检查前端端口3000
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', 3000))
    sock.close()
    
    if result == 0:
        print("✅ 前端端口3000正在监听")
        frontend_running = True
    else:
        print("❌ 前端端口3000未监听")
        frontend_running = False
    
    return backend_running, frontend_running

def main():
    print("=" * 50)
    print("🚀 航天风险管理系统 - 完整测试")
    print("=" * 50)
    print()
    
    # 检查端口
    backend_running, frontend_running = check_ports()
    
    if not backend_running:
        print("⚠️ 后端未运行，请先启动后端服务")
        print("启动命令: cd demo_risk/backend && python main.py")
        
    if not frontend_running:
        print("⚠️ 前端未运行，请先启动前端服务")
        print("启动命令: cd demo_risk/frontend/vue && npm run serve")
        
    if not (backend_running and frontend_running):
        return
    
    print()
    
    # 测试后端
    backend_ok = test_backend()
    print()
    
    # 测试前端
    frontend_ok = test_frontend()
    print()
    
    # 总结
    print("=" * 50)
    print("📊 测试结果总结")
    print("=" * 50)
    
    if backend_ok and frontend_ok:
        print("🎉 系统测试通过！")
        print("🌐 Vue前端地址: http://localhost:3000")
        print("🔧 FastAPI后端地址: http://localhost:8001")
        print("🖼️ Rocket.png图片: http://localhost:8001/static/Rocket.png")
    else:
        print("❌ 系统测试失败")
        if not backend_ok:
            print("  - 后端服务有问题")
        if not frontend_ok:
            print("  - 前端服务有问题")

if __name__ == "__main__":
    main()
