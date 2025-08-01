#!/usr/bin/env python3
"""
航天风险管理系统 - 系统完整性检查脚本
检查所有前端和后端文件是否完整
"""

import os
import json
from pathlib import Path

def check_file_exists(file_path, description=""):
    """检查文件是否存在"""
    if os.path.exists(file_path):
        print(f"✅ {description}: {file_path}")
        return True
    else:
        print(f"❌ {description}: {file_path} (缺失)")
        return False

def check_directory_structure():
    """检查目录结构"""
    print("=" * 60)
    print("🔍 检查系统目录结构")
    print("=" * 60)
    
    directories = [
        ("backend", "FastAPI后端目录"),
        ("frontend", "前端根目录"),
        ("frontend/vue", "Vue.js前端目录"),
        ("frontend/vue/src", "Vue源码目录"),
        ("frontend/vue/src/components", "Vue组件目录"),
        ("frontend/vue/src/utils", "Vue工具目录"),
        ("frontend/react", "React前端目录"),
        ("frontend/react/src", "React源码目录"),
        ("frontend/react/src/components", "React组件目录"),
        ("frontend/react/src/utils", "React工具目录"),
    ]
    
    all_exist = True
    for dir_path, description in directories:
        if os.path.exists(dir_path):
            print(f"✅ {description}: {dir_path}")
        else:
            print(f"❌ {description}: {dir_path} (缺失)")
            all_exist = False
    
    return all_exist

def check_backend_files():
    """检查后端文件"""
    print("\n" + "=" * 60)
    print("🔍 检查FastAPI后端文件")
    print("=" * 60)
    
    backend_files = [
        ("backend/main.py", "FastAPI主文件"),
        ("app.py", "Streamlit应用文件"),
        ("data_preprocessing.py", "数据预处理模块"),
        ("risk_identification.py", "风险识别模块"),
        ("risk_assessment.py", "风险评估模块"),
        ("risk_response.py", "风险应对模块"),
        ("report_generator.py", "报告生成模块"),
    ]
    
    all_exist = True
    for file_path, description in backend_files:
        if not check_file_exists(file_path, description):
            all_exist = False
    
    return all_exist

def check_vue_files():
    """检查Vue前端文件"""
    print("\n" + "=" * 60)
    print("🔍 检查Vue.js前端文件")
    print("=" * 60)
    
    vue_files = [
        ("frontend/vue/package.json", "Vue项目配置"),
        ("frontend/vue/vite.config.js", "Vite配置"),
        ("frontend/vue/index.html", "Vue入口HTML"),
        ("frontend/vue/src/main.js", "Vue主文件"),
        ("frontend/vue/src/App.vue", "Vue根组件"),
        ("frontend/vue/src/utils/api.js", "Vue API工具"),
        ("frontend/vue/src/components/Overview.vue", "系统概览组件"),
        ("frontend/vue/src/components/RiskIdentification.vue", "风险识别组件"),
        ("frontend/vue/src/components/RiskAssessment.vue", "风险评估组件"),
        ("frontend/vue/src/components/RiskResponse.vue", "风险应对组件"),
        ("frontend/vue/src/components/FileImport.vue", "文件导入组件"),
        ("frontend/vue/src/components/ReportGeneration.vue", "报告生成组件"),
        ("frontend/vue/src/components/Visualization.vue", "可视化组件"),
    ]
    
    all_exist = True
    for file_path, description in vue_files:
        if not check_file_exists(file_path, description):
            all_exist = False
    
    return all_exist

def check_react_files():
    """检查React前端文件"""
    print("\n" + "=" * 60)
    print("🔍 检查React前端文件")
    print("=" * 60)
    
    react_files = [
        ("frontend/react/package.json", "React项目配置"),
        ("frontend/react/vite.config.js", "Vite配置"),
        ("frontend/react/index.html", "React入口HTML"),
        ("frontend/react/src/main.jsx", "React主文件"),
        ("frontend/react/src/App.jsx", "React根组件"),
        ("frontend/react/src/index.css", "React样式文件"),
        ("frontend/react/src/utils/api.js", "React API工具"),
        ("frontend/react/src/components/Overview.jsx", "系统概览组件"),
        ("frontend/react/src/components/RiskIdentification.jsx", "风险识别组件"),
        ("frontend/react/src/components/RiskAssessment.jsx", "风险评估组件"),
        ("frontend/react/src/components/RiskResponse.jsx", "风险应对组件"),
        ("frontend/react/src/components/FileImport.jsx", "文件导入组件"),
        ("frontend/react/src/components/ReportGeneration.jsx", "报告生成组件"),
        ("frontend/react/src/components/Visualization.jsx", "可视化组件"),
    ]
    
    all_exist = True
    for file_path, description in react_files:
        if not check_file_exists(file_path, description):
            all_exist = False
    
    return all_exist

def check_startup_scripts():
    """检查启动脚本"""
    print("\n" + "=" * 60)
    print("🔍 检查启动脚本")
    print("=" * 60)
    
    scripts = [
        ("start_all.bat", "总启动脚本"),
        ("start_backend.bat", "后端启动脚本"),
        ("start_vue.bat", "Vue启动脚本"),
        ("start_react.bat", "React启动脚本"),
    ]
    
    all_exist = True
    for file_path, description in scripts:
        if not check_file_exists(file_path, description):
            all_exist = False
    
    return all_exist

def check_package_json_dependencies():
    """检查package.json依赖"""
    print("\n" + "=" * 60)
    print("🔍 检查前端依赖配置")
    print("=" * 60)
    
    # 检查Vue依赖
    vue_package_path = "frontend/vue/package.json"
    if os.path.exists(vue_package_path):
        try:
            with open(vue_package_path, 'r', encoding='utf-8') as f:
                vue_package = json.load(f)
            
            vue_deps = vue_package.get('dependencies', {})
            required_vue_deps = ['vue', 'vue-router', 'axios', 'element-plus', 'echarts']
            
            print("Vue.js 依赖检查:")
            for dep in required_vue_deps:
                if dep in vue_deps:
                    print(f"  ✅ {dep}: {vue_deps[dep]}")
                else:
                    print(f"  ❌ {dep}: 缺失")
        except Exception as e:
            print(f"❌ Vue package.json 解析失败: {e}")
    
    # 检查React依赖
    react_package_path = "frontend/react/package.json"
    if os.path.exists(react_package_path):
        try:
            with open(react_package_path, 'r', encoding='utf-8') as f:
                react_package = json.load(f)
            
            react_deps = react_package.get('dependencies', {})
            required_react_deps = ['react', 'react-dom', 'react-router-dom', 'antd', 'axios', 'echarts-for-react']
            
            print("\nReact 依赖检查:")
            for dep in required_react_deps:
                if dep in react_deps:
                    print(f"  ✅ {dep}: {react_deps[dep]}")
                else:
                    print(f"  ❌ {dep}: 缺失")
        except Exception as e:
            print(f"❌ React package.json 解析失败: {e}")

def main():
    """主函数"""
    print("🚀 航天风险管理系统 - 完整性检查")
    print("检查时间:", os.popen('date /t').read().strip() if os.name == 'nt' else os.popen('date').read().strip())
    
    # 切换到脚本所在目录
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    results = []
    results.append(check_directory_structure())
    results.append(check_backend_files())
    results.append(check_vue_files())
    results.append(check_react_files())
    results.append(check_startup_scripts())
    
    # 检查依赖配置
    check_package_json_dependencies()
    
    # 总结
    print("\n" + "=" * 60)
    print("📊 检查结果总结")
    print("=" * 60)
    
    if all(results):
        print("🎉 所有检查通过！系统文件完整。")
        print("\n📋 下一步操作:")
        print("1. 运行 start_all.bat 启动所有服务")
        print("2. 或者分别启动各个服务:")
        print("   - start_backend.bat (FastAPI后端)")
        print("   - start_vue.bat (Vue前端)")
        print("   - start_react.bat (React前端)")
        print("   - streamlit run app.py (Streamlit前端)")
    else:
        print("⚠️  发现缺失文件，请检查上述标记为❌的项目。")
    
    print("\n🌐 服务地址:")
    print("- FastAPI后端: http://localhost:8000")
    print("- Vue.js前端: http://localhost:3000")
    print("- React前端: http://localhost:3001")
    print("- Streamlit前端: http://localhost:8501")

if __name__ == "__main__":
    main()
