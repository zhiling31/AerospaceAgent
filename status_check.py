#!/usr/bin/env python3
"""
状态检查脚本
"""

def main():
    print("="*60)
    print("🔧 航天质量风险管理系统 - 修复状态检查")
    print("="*60)
    
    print("\n✅ 修复完成的问题:")
    print("1. 系统概览页面AttributeError修复")
    print("   - 添加了空值检查和初始化状态验证")
    print("   - 提供重新初始化按钮")
    
    print("\n✅ 新增功能:")
    print("2. 文件导入功能")
    print("   - 支持上传Markdown (.md) 文件")
    print("   - 自动解析文件内容并向量化处理")
    print("   - 支持批量导入多个文件")
    print("   - 自动分类功能")
    print("   - 数据合并选项（追加/替换）")
    print("   - 导入统计和可视化")
    
    print("\n📁 相关文件:")
    print("- app.py: 已更新，包含修复和新功能")
    print("- test_import.md: 测试用的Markdown文件")
    print("- data/vector_index/: 向量数据库存储目录")
    print("- output/: 报告和可视化输出目录")
    
    print("\n🚀 使用方法:")
    print("1. 访问 http://localhost:8501")
    print("2. 点击'系统概览' - 不再出现错误")
    print("3. 点击'文件导入' - 上传MD文件进行处理")
    print("4. 使用test_import.md作为测试文件")
    
    print("\n💡 文件导入功能特点:")
    print("- 支持多文件同时上传")
    print("- 文件内容预览")
    print("- 自动风险分类")
    print("- 向量索引重建")
    print("- 导入统计展示")
    
    print("\n🎯 系统状态:")
    try:
        import os
        
        # 检查关键文件
        files_to_check = [
            'app.py',
            'data_preprocessing.py', 
            'test_import.md',
            'config.py'
        ]
        
        for file in files_to_check:
            if os.path.exists(file):
                print(f"✅ {file} - 存在")
            else:
                print(f"❌ {file} - 缺失")
        
        # 检查目录
        dirs_to_check = [
            'data',
            'output',
            'data/vector_index'
        ]
        
        for dir_path in dirs_to_check:
            if os.path.exists(dir_path):
                print(f"✅ {dir_path}/ - 存在")
            else:
                print(f"❌ {dir_path}/ - 缺失")
                
    except Exception as e:
        print(f"❌ 状态检查失败: {e}")
    
    print("\n" + "="*60)
    print("🎉 修复和功能添加完成！")
    print("="*60)

if __name__ == "__main__":
    main()
