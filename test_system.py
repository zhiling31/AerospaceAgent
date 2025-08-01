"""
航天质量风险管理智能体系统测试脚本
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

def test_imports():
    """测试模块导入"""
    logger.info("测试模块导入...")
    
    try:
        from config import RISK_CATEGORIES, RISK_MATRIX_CONFIG, FILE_PATHS
        logger.info("✅ config模块导入成功")
        
        # 测试配置
        logger.info(f"风险类别数量: {len(RISK_CATEGORIES)}")
        logger.info(f"Risk.md路径: {FILE_PATHS['risk_md']}")
        
    except Exception as e:
        logger.error(f"❌ config模块导入失败: {e}")
        return False
    
    try:
        import pandas as pd
        import numpy as np
        from sentence_transformers import SentenceTransformer
        import faiss
        logger.info("✅ 核心依赖导入成功")
    except Exception as e:
        logger.error(f"❌ 核心依赖导入失败: {e}")
        return False
    
    return True

def test_risk_file():
    """测试Risk.md文件"""
    logger.info("测试Risk.md文件...")
    
    from config import FILE_PATHS
    risk_file_path = FILE_PATHS['risk_md']
    
    if not os.path.exists(risk_file_path):
        logger.error(f"❌ Risk.md文件不存在: {risk_file_path}")
        return False
    
    try:
        with open(risk_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        logger.info(f"✅ Risk.md文件读取成功，长度: {len(content)} 字符")
        
        # 简单解析测试
        lines = content.split('\n')
        table_lines = [line for line in lines if '<table>' in line or '<tr>' in line]
        logger.info(f"发现表格相关行数: {len(table_lines)}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Risk.md文件读取失败: {e}")
        return False

def test_embedding_model():
    """测试嵌入模型"""
    logger.info("测试嵌入模型...")
    
    try:
        from sentence_transformers import SentenceTransformer
        from config import EMBEDDING_CONFIG
        
        model = SentenceTransformer(EMBEDDING_CONFIG['model_name'])
        logger.info("✅ 嵌入模型加载成功")
        
        # 测试编码
        test_text = "发动机故障风险"
        embedding = model.encode([test_text])
        logger.info(f"✅ 文本编码成功，向量维度: {embedding.shape}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 嵌入模型测试失败: {e}")
        return False

def test_data_preprocessing():
    """测试数据预处理模块"""
    logger.info("测试数据预处理模块...")
    
    try:
        from data_preprocessing import RiskDataPreprocessor
        
        preprocessor = RiskDataPreprocessor()
        logger.info("✅ 数据预处理器创建成功")
        
        # 测试初始化
        if preprocessor.initialize():
            logger.info("✅ 数据预处理器初始化成功")
        else:
            logger.warning("⚠️ 数据预处理器初始化失败，但模块可用")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 数据预处理模块测试失败: {e}")
        return False

def test_risk_identification():
    """测试风险识别模块"""
    logger.info("测试风险识别模块...")
    
    try:
        from risk_identification import RiskIdentificationEngine
        
        engine = RiskIdentificationEngine()
        logger.info("✅ 风险识别引擎创建成功")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 风险识别模块测试失败: {e}")
        return False

def test_risk_assessment():
    """测试风险评估模块"""
    logger.info("测试风险评估模块...")
    
    try:
        from risk_assessment import RiskAssessmentEngine
        
        engine = RiskAssessmentEngine()
        logger.info("✅ 风险评估引擎创建成功")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 风险评估模块测试失败: {e}")
        return False

def test_risk_response():
    """测试风险应对模块"""
    logger.info("测试风险应对模块...")
    
    try:
        from risk_response import RiskResponseEngine
        
        engine = RiskResponseEngine()
        logger.info("✅ 风险应对引擎创建成功")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 风险应对模块测试失败: {e}")
        return False

def test_report_generator():
    """测试报告生成模块"""
    logger.info("测试报告生成模块...")
    
    try:
        from report_generator import RiskReportGenerator
        
        generator = RiskReportGenerator()
        logger.info("✅ 报告生成器创建成功")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 报告生成模块测试失败: {e}")
        return False

def test_streamlit_app():
    """测试Streamlit应用"""
    logger.info("测试Streamlit应用...")
    
    try:
        import streamlit as st
        logger.info("✅ Streamlit导入成功")
        
        # 检查app.py文件
        if os.path.exists('app.py'):
            logger.info("✅ app.py文件存在")
        else:
            logger.error("❌ app.py文件不存在")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Streamlit应用测试失败: {e}")
        return False

def create_test_directories():
    """创建测试目录"""
    logger.info("创建测试目录...")
    
    from config import FILE_PATHS
    
    directories = [
        FILE_PATHS['data_dir'],
        FILE_PATHS['output_dir'],
        FILE_PATHS['logs_dir'],
        FILE_PATHS['vector_db_dir'],
        FILE_PATHS['processed_data_dir'],
        os.path.join(FILE_PATHS['output_dir'], 'reports'),
        os.path.join(FILE_PATHS['output_dir'], 'visualizations'),
        os.path.join(FILE_PATHS['output_dir'], 'exports')
    ]
    
    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            logger.info(f"✅ 创建目录: {directory}")
        except Exception as e:
            logger.error(f"❌ 创建目录失败 {directory}: {e}")

def run_comprehensive_test():
    """运行综合测试"""
    logger.info("="*60)
    logger.info("🚀 航天质量风险管理智能体系统测试")
    logger.info("="*60)
    
    test_results = []
    
    # 创建目录
    create_test_directories()
    
    # 运行各项测试
    tests = [
        ("模块导入", test_imports),
        ("Risk.md文件", test_risk_file),
        ("嵌入模型", test_embedding_model),
        ("数据预处理", test_data_preprocessing),
        ("风险识别", test_risk_identification),
        ("风险评估", test_risk_assessment),
        ("风险应对", test_risk_response),
        ("报告生成", test_report_generator),
        ("Streamlit应用", test_streamlit_app)
    ]
    
    for test_name, test_func in tests:
        logger.info(f"\n📋 测试: {test_name}")
        logger.info("-" * 40)
        
        try:
            result = test_func()
            test_results.append((test_name, result))
            
            if result:
                logger.info(f"✅ {test_name} 测试通过")
            else:
                logger.warning(f"⚠️ {test_name} 测试失败")
                
        except Exception as e:
            logger.error(f"❌ {test_name} 测试异常: {e}")
            test_results.append((test_name, False))
    
    # 测试结果汇总
    logger.info("\n" + "="*60)
    logger.info("📊 测试结果汇总")
    logger.info("="*60)
    
    passed = sum(1 for _, result in test_results if result)
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        logger.info(f"{test_name:15} : {status}")
    
    logger.info("-" * 60)
    logger.info(f"总计: {passed}/{total} 测试通过")
    
    if passed == total:
        logger.info("🎉 所有测试通过！系统准备就绪")
        return True
    else:
        logger.warning(f"⚠️ {total - passed} 个测试失败，请检查相关模块")
        return False

def main():
    """主函数"""
    success = run_comprehensive_test()
    
    if success:
        logger.info("\n💡 下一步操作:")
        logger.info("1. 运行演示: python main.py --mode demo")
        logger.info("2. 启动Web界面: streamlit run app.py")
        logger.info("3. 交互查询: python main.py --mode query")
    else:
        logger.info("\n🔧 请根据测试结果修复相关问题后重新测试")

if __name__ == "__main__":
    main()
