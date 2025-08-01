#!/usr/bin/env python3
"""
Vue系统状态检查脚本
检查Vue前端和FastAPI后端的运行状态
"""

import requests
import time
import sys
from urllib.parse import urljoin

def check_service(url, service_name, timeout=5):
    """检查服务是否可访问"""
    try:
        response = requests.get(url, timeout=timeout)
        if response.status_code == 200:
            print(f"✅ {service_name} 运行正常 - {url}")
            return True, response
        else:
            print(f"❌ {service_name} 返回错误状态码 {response.status_code} - {url}")
            return False, response
    except requests.exceptions.ConnectionError:
        print(f"❌ {service_name} 连接失败 - {url}")
        return False, None
    except requests.exceptions.Timeout:
        print(f"❌ {service_name} 连接超时 - {url}")
        return False, None
    except Exception as e:
        print(f"❌ {service_name} 检查失败: {e} - {url}")
        return False, None

def check_api_endpoints(base_url):
    """检查API端点"""
    endpoints = [
        ('/', '根路径'),
        ('/overview', '概览API'),
        ('/risks?limit=5', '风险列表API'),
    ]
    
    print(f"\n🔍 检查API端点 - {base_url}")
    all_ok = True
    
    for endpoint, name in endpoints:
        url = urljoin(base_url, endpoint)
        success, response = check_service(url, name)
        if success and response:
            try:
                data = response.json()
                if endpoint == '/overview':
                    print(f"   📊 总风险数: {data.get('total_risks', 'N/A')}, 高风险数: {data.get('high_risks', 'N/A')}")
                elif endpoint.startswith('/risks'):
                    risks = data.get('risks', [])
                    print(f"   📋 返回风险项目数: {len(risks)}")
            except:
                print(f"   ⚠️  响应不是有效的JSON格式")
        all_ok = all_ok and success
    
    return all_ok

def check_static_files(base_url):
    """检查静态文件访问"""
    print(f"\n🖼️  检查静态文件访问")
    rocket_url = urljoin(base_url, '/static/Rocket.png')
    success, response = check_service(rocket_url, 'Rocket.png图片')
    if success and response:
        print(f"   📏 图片大小: {len(response.content)} bytes")
    return success

def main():
    print("🚀 航天风险管理系统 - Vue前端系统状态检查")
    print("=" * 60)
    
    # 服务配置
    vue_frontend_url = "http://localhost:5173"
    backend_api_url = "http://localhost:8001"
    
    # 检查Vue前端
    print("\n1️⃣ 检查Vue前端服务")
    vue_ok, _ = check_service(vue_frontend_url, "Vue前端")
    
    # 检查后端API
    print("\n2️⃣ 检查FastAPI后端服务")
    backend_ok, _ = check_service(backend_api_url, "FastAPI后端")
    
    # 检查API端点
    api_ok = False
    if backend_ok:
        api_ok = check_api_endpoints(backend_api_url)
    
    # 检查静态文件
    static_ok = False
    if backend_ok:
        static_ok = check_static_files(backend_api_url)
    
    # 总结
    print("\n" + "=" * 60)
    print("📋 系统状态总结:")
    print(f"   Vue前端 (端口5173): {'✅ 正常' if vue_ok else '❌ 异常'}")
    print(f"   FastAPI后端 (端口8001): {'✅ 正常' if backend_ok else '❌ 异常'}")
    print(f"   API端点: {'✅ 正常' if api_ok else '❌ 异常'}")
    print(f"   静态文件: {'✅ 正常' if static_ok else '❌ 异常'}")
    
    if vue_ok and backend_ok and api_ok:
        print("\n🎉 系统完全正常！可以访问:")
        print(f"   Vue前端: {vue_frontend_url}")
        print(f"   API文档: {backend_api_url}/docs")
        return 0
    else:
        print("\n⚠️  系统存在问题，请检查服务状态")
        return 1

if __name__ == "__main__":
    sys.exit(main())
