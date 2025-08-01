"""
验证修复效果
"""

import sys
from pathlib import Path

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def verify_overview_fix():
    """验证系统概览修复"""
    print("🔍 验证系统概览修复...")
    
    try:
        from data_preprocessing import RiskDataPreprocessor
        
        # 创建预处理器
        preprocessor = RiskDataPreprocessor()
        
        # 测试初始化
        if preprocessor.initialize():
            print("✅ 数据预处理器初始化成功")
            
            # 检查processed_data
            if hasattr(preprocessor, 'processed_data') and preprocessor.processed_data:
                print(f"✅ processed_data存在，包含 {len(preprocessor.processed_data)} 个项目")
                print("✅ 系统概览页面应该可以正常显示")
            else:
                print("⚠️ processed_data为空，但不会导致错误")
            
            return True
        else:
            print("❌ 初始化失败")
            return False
            
    except Exception as e:
        print(f"❌ 验证失败: {e}")
        return False

def verify_file_import_feature():
    """验证文件导入功能"""
    print("\n🔍 验证文件导入功能...")
    
    try:
        # 检查app.py中的文件导入功能
        with open('app.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        required_functions = [
            'show_file_import',
            '_process_file_import',
            '_parse_imported_file',
            '_create_data_item',
            '_auto_categorize_content',
            '_rebuild_vector_index',
            '_show_import_statistics'
        ]
        
        missing_functions = []
        for func in required_functions:
            if func not in content:
                missing_functions.append(func)
        
        if not missing_functions:
            print("✅ 所有文件导入功能已添加")
            
            # 检查导航菜单
            if '"文件导入"' in content:
                print("✅ 导航菜单已更新")
            else:
                print("⚠️ 导航菜单可能未更新")
            
            return True
        else:
            print(f"❌ 缺少功能: {missing_functions}")
            return False
            
    except Exception as e:
        print(f"❌ 验证失败: {e}")
        return False

def verify_test_file():
    """验证测试文件"""
    print("\n🔍 验证测试文件...")
    
    try:
        import os
        
        if os.path.exists('test_import.md'):
            with open('test_import.md', 'r', encoding='utf-8') as f:
                content = f.read()
            
            print(f"✅ 测试文件存在，长度: {len(content)} 字符")
            
            # 检查内容结构
            lines = content.split('\n')
            headers = [line for line in lines if line.startswith('#')]
            print(f"✅ 包含 {len(headers)} 个标题")
            
            return True
        else:
            print("❌ 测试文件不存在")
            return False
            
    except Exception as e:
        print(f"❌ 验证失败: {e}")
        return False

def main():
    """主验证函数"""
    print("="*60)
    print("🔧 修复效果验证")
    print("="*60)
    
    tests = [
        ("系统概览修复", verify_overview_fix),
        ("文件导入功能", verify_file_import_feature),
        ("测试文件", verify_test_file)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} 验证异常: {e}")
            results.append((test_name, False))
    
    # 结果汇总
    print("\n" + "="*60)
    print("📊 验证结果汇总")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name:15} : {status}")
    
    print("-" * 60)
    print(f"总计: {passed}/{total} 验证通过")
    
    if passed == total:
        print("\n🎉 所有修复验证通过！")
        print("\n💡 使用说明:")
        print("1. 访问 http://localhost:8501")
        print("2. 点击'系统概览' - 应该不再出现AttributeError")
        print("3. 点击'文件导入' - 可以上传MD文件进行向量化处理")
        print("4. 上传的文件会自动分类并与现有数据合并")
        print("5. 可以使用test_import.md作为测试文件")
    else:
        print(f"\n⚠️ {total - passed} 个验证失败，请检查相关功能")

if __name__ == "__main__":
    main()
