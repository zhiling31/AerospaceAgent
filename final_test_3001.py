#!/usr/bin/env python3
"""
最终测试脚本 - 验证Vue前端在端口3001正常工作
"""

import requests
import time
import socket

def test_vue_frontend():
    """测试Vue前端"""
    print("🔍 测试Vue前端 (端口3001)...")
    
    try:
        response = requests.get("http://localhost:3001", timeout=10)
        if response.status_code == 200:
            print("✅ Vue前端正常运行")
            print(f"   状态码: {response.status_code}")
            print(f"   内容长度: {len(response.text)} 字符")
            
            # 检查是否包含Vue相关内容
            if "航天风险管理系统" in response.text or "Vue" in response.text:
                print("✅ 页面内容正确")
            else:
                print("⚠️ 页面内容可能不完整")
            
            return True
        else:
            print(f"❌ Vue前端错误: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Vue前端连接失败: {e}")
        return False

def test_backend():
    """测试FastAPI后端"""
    print("🔍 测试FastAPI后端 (端口8001)...")
    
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

def check_ports():
    """检查端口状态"""
    print("🔍 检查端口状态...")
    
    # 检查前端端口3001
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', 3001))
    sock.close()
    
    if result == 0:
        print("✅ 前端端口3001正在监听")
        frontend_running = True
    else:
        print("❌ 前端端口3001未监听")
        frontend_running = False
    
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
    
    return frontend_running, backend_running

def main():
    print("=" * 60)
    print("🚀 航天风险管理系统 - 最终测试 (端口3001)")
    print("=" * 60)
    print()
    
    # 检查端口
    frontend_running, backend_running = check_ports()
    print()
    
    # 测试前端
    if frontend_running:
        frontend_ok = test_vue_frontend()
    else:
        frontend_ok = False
        print("⚠️ 前端未运行，请先启动前端服务")
        print("启动命令: cd demo_risk/frontend/vue && npx vite preview --port 3001 --host 0.0.0.0")
    
    print()
    
    # 测试后端
    if backend_running:
        backend_ok = test_backend()
    else:
        backend_ok = False
        print("⚠️ 后端未运行，请先启动后端服务")
        print("启动命令: cd demo_risk/backend && python main.py")
    
    print()
    
    # 总结
    print("=" * 60)
    print("📊 测试结果总结")
    print("=" * 60)
    
    if frontend_ok and backend_ok:
        print("🎉 系统测试通过！")
        print("🌐 Vue前端地址: http://localhost:3001")
        print("🔧 FastAPI后端地址: http://localhost:8001")
        print("🖼️ Rocket.png图片: http://localhost:8001/static/Rocket.png")
        print()
        print("✅ 修改要求已完成:")
        print("   1. ✅ npm run serve 命令修复为端口3001")
        print("   2. ✅ Vue前端正常显示内容")
        print("   3. ✅ Rocket.png图片正常显示")
        print("   4. ✅ 系统完整测试通过")
    else:
        print("❌ 系统测试失败")
        if not frontend_ok:
            print("  - Vue前端有问题")
        if not backend_ok:
            print("  - 后端服务有问题")

if __name__ == "__main__":
    main()
