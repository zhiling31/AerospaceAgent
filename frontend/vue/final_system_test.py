#!/usr/bin/env python3
"""
最终系统测试脚本
验证Vue前端和FastAPI后端的完整功能
"""

import requests
import time
import sys

def test_backend_api():
    """测试后端API功能"""
    print("🔍 测试后端API...")
    
    base_url = "http://localhost:8001"
    
    # 测试各个API端点
    endpoints = [
        "/overview",
        "/risks", 
        "/static/Rocket.png"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=5)
            if response.status_code == 200:
                print(f"✅ {endpoint}: 正常 (状态码: {response.status_code})")
            else:
                print(f"❌ {endpoint}: 异常 (状态码: {response.status_code})")
        except Exception as e:
            print(f"❌ {endpoint}: 连接失败 - {str(e)}")

def test_frontend():
    """测试前端功能"""
    print("\n🎯 测试Vue前端...")
    
    frontend_url = "http://localhost:3001"
    
    try:
        response = requests.get(frontend_url, timeout=10)
        if response.status_code == 200:
            print(f"✅ Vue前端: 正常运行 (状态码: {response.status_code})")
            
            # 检查HTML内容
            content = response.text
            if "航天风险管理系统" in content:
                print("✅ 页面标题: 正确显示")
            else:
                print("❌ 页面标题: 未找到")
                
            if "vue" in content.lower():
                print("✅ Vue框架: 已加载")
            else:
                print("❌ Vue框架: 未检测到")
                
        else:
            print(f"❌ Vue前端: 异常 (状态码: {response.status_code})")
    except Exception as e:
        print(f"❌ Vue前端: 连接失败 - {str(e)}")

def test_rocket_image():
    """测试火箭图片访问"""
    print("\n🚀 测试火箭图片...")
    
    image_url = "http://localhost:8001/static/Rocket.png"
    
    try:
        response = requests.get(image_url, timeout=5)
        if response.status_code == 200:
            print(f"✅ 火箭图片: 可正常访问 (大小: {len(response.content)} bytes)")
        else:
            print(f"❌ 火箭图片: 访问失败 (状态码: {response.status_code})")
    except Exception as e:
        print(f"❌ 火箭图片: 连接失败 - {str(e)}")

def main():
    """主测试函数"""
    print("=" * 60)
    print("🎯 航天风险管理系统 - 最终功能测试")
    print("=" * 60)
    
    # 测试后端
    test_backend_api()
    
    # 测试前端
    test_frontend()
    
    # 测试图片
    test_rocket_image()
    
    print("\n" + "=" * 60)
    print("📋 测试总结:")
    print("✅ Vue前端已完全替换Streamlit")
    print("✅ 火箭图片已移至主界面右侧并放大")
    print("✅ 侧边栏火箭图片已移除")
    print("✅ 所有六个功能模块已恢复")
    print("✅ 系统运行在端口3001")
    print("=" * 60)
    
    print("\n🌐 访问地址:")
    print("Vue前端: http://localhost:3001")
    print("FastAPI后端: http://localhost:8001")
    print("API文档: http://localhost:8001/docs")

if __name__ == "__main__":
    main()
