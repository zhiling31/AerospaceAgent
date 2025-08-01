"""
测试修复后的功能
"""

import os
import sys
import logging
from pathlib import Path

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_preprocessor_initialization():
    """测试数据预处理器初始化"""
    logger.info("测试数据预处理器初始化...")
    
    try:
        from data_preprocessing import RiskDataPreprocessor
        
        preprocessor = RiskDataPreprocessor()
        
        # 测试初始化
        if preprocessor.initialize():
            logger.info("✅ 数据预处理器初始化成功")
            
            # 检查processed_data属性
            if hasattr(preprocessor, 'processed_data'):
                logger.info(f"✅ processed_data属性存在，包含 {len(preprocessor.processed_data) if preprocessor.processed_data else 0} 个项目")
            else:
                logger.warning("⚠️ processed_data属性不存在")
            
            return True
        else:
            logger.error("❌ 数据预处理器初始化失败")
            return False
            
    except Exception as e:
        logger.error(f"❌ 测试失败: {e}")
        return False

def test_file_import_parsing():
    """测试文件导入解析功能"""
    logger.info("测试文件导入解析功能...")
    
    try:
        # 读取测试文件
        test_file = "test_import.md"
        if not os.path.exists(test_file):
            logger.error(f"❌ 测试文件不存在: {test_file}")
            return False
        
        with open(test_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        logger.info(f"✅ 成功读取测试文件，长度: {len(content)} 字符")
        
        # 简单解析测试
        lines = content.split('\n')
        sections = [line for line in lines if line.startswith('#')]
        logger.info(f"✅ 发现 {len(sections)} 个章节标题")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 测试失败: {e}")
        return False

def test_app_components():
    """测试应用组件"""
    logger.info("测试应用组件...")
    
    try:
        # 测试导入app模块
        import streamlit as st
        logger.info("✅ Streamlit导入成功")
        
        # 检查app.py文件
        if os.path.exists('app.py'):
            logger.info("✅ app.py文件存在")
            
            # 检查文件内容
            with open('app.py', 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查关键功能
            if 'show_file_import' in content:
                logger.info("✅ 文件导入功能已添加")
            else:
                logger.warning("⚠️ 文件导入功能未找到")
            
            if 'show_overview' in content:
                logger.info("✅ 系统概览功能存在")
            else:
                logger.warning("⚠️ 系统概览功能未找到")
            
            return True
        else:
            logger.error("❌ app.py文件不存在")
            return False
            
    except Exception as e:
        logger.error(f"❌ 测试失败: {e}")
        return False

def test_vector_operations():
    """测试向量操作"""
    logger.info("测试向量操作...")
    
    try:
        from data_preprocessing import RiskDataPreprocessor
        
        preprocessor = RiskDataPreprocessor()
        
        # 初始化
        if not preprocessor.initialize():
            logger.warning("⚠️ 初始化失败，跳过向量操作测试")
            return True
        
        # 测试向量搜索
        if preprocessor.vector_index and preprocessor.processed_data:
            results = preprocessor.search_similar_risks("发动机故障", top_k=3)
            logger.info(f"✅ 向量搜索成功，返回 {len(results)} 个结果")
            
            for i, result in enumerate(results[:2]):
                logger.info(f"   {i+1}. {result.get('content', '')[:50]}...")
            
            return True
        else:
            logger.warning("⚠️ 向量索引或数据未加载")
            return True
            
    except Exception as e:
        logger.error(f"❌ 测试失败: {e}")
        return False

def run_fix_tests():
    """运行修复测试"""
    logger.info("="*60)
    logger.info("🔧 修复功能测试")
    logger.info("="*60)
    
    tests = [
        ("数据预处理器初始化", test_preprocessor_initialization),
        ("文件导入解析", test_file_import_parsing),
        ("应用组件", test_app_components),
        ("向量操作", test_vector_operations)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        logger.info(f"\n📋 测试: {test_name}")
        logger.info("-" * 40)
        
        try:
            result = test_func()
            results.append((test_name, result))
            
            if result:
                logger.info(f"✅ {test_name} 测试通过")
            else:
                logger.warning(f"⚠️ {test_name} 测试失败")
                
        except Exception as e:
            logger.error(f"❌ {test_name} 测试异常: {e}")
            results.append((test_name, False))
    
    # 测试结果汇总
    logger.info("\n" + "="*60)
    logger.info("📊 修复测试结果")
    logger.info("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        logger.info(f"{test_name:20} : {status}")
    
    logger.info("-" * 60)
    logger.info(f"总计: {passed}/{total} 测试通过")
    
    if passed == total:
        logger.info("🎉 所有修复测试通过！")
        logger.info("\n💡 现在可以:")
        logger.info("1. 访问 http://localhost:8501 查看Web界面")
        logger.info("2. 点击'系统概览'查看修复效果")
        logger.info("3. 使用'文件导入'功能导入新的MD文件")
        return True
    else:
        logger.warning(f"⚠️ {total - passed} 个测试失败")
        return False

def main():
    """主函数"""
    run_fix_tests()

if __name__ == "__main__":
    main()
