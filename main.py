"""
航天质量风险管理智能体主启动脚本
"""

import os
import sys
import logging
import argparse
from pathlib import Path

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from config import FILE_PATHS, LLM_CONFIG
from data_preprocessing import RiskDataPreprocessor
from risk_identification import RiskIdentificationEngine
from risk_assessment import RiskAssessmentEngine
from risk_response import RiskResponseEngine
from report_generator import RiskReportGenerator

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('risk_management.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class RiskManagementSystem:
    """航天质量风险管理系统主类"""
    
    def __init__(self):
        self.preprocessor = RiskDataPreprocessor()
        self.identification_engine = RiskIdentificationEngine()
        self.assessment_engine = RiskAssessmentEngine()
        self.response_engine = RiskResponseEngine()
        self.report_generator = RiskReportGenerator()
        
    def initialize_system(self):
        """初始化系统"""
        logger.info("开始初始化航天质量风险管理系统")
        
        # 创建必要的目录
        self._create_directories()
        
        # 检查Risk.md文件是否存在
        risk_file_path = FILE_PATHS['risk_md']
        if not os.path.exists(risk_file_path):
            logger.error(f"Risk.md文件不存在: {risk_file_path}")
            logger.info("请确保Risk.md文件位于根目录")
            return False
        
        # 初始化数据预处理模块
        logger.info("初始化数据预处理模块...")
        if not self.preprocessor.initialize():
            logger.error("数据预处理模块初始化失败")
            return False
        
        # 处理Risk.md文件
        logger.info("处理Risk.md文件...")
        if not self.preprocessor.process_risk_file(risk_file_path):
            logger.error("Risk.md文件处理失败")
            return False
        
        # 初始化其他引擎
        logger.info("初始化风险识别引擎...")
        if not self.identification_engine.initialize():
            logger.error("风险识别引擎初始化失败")
            return False
        
        logger.info("初始化风险评估引擎...")
        if not self.assessment_engine.initialize():
            logger.error("风险评估引擎初始化失败")
            return False
        
        logger.info("初始化风险应对引擎...")
        if not self.response_engine.initialize():
            logger.error("风险应对引擎初始化失败")
            return False
        
        logger.info("初始化报告生成器...")
        if not self.report_generator.initialize():
            logger.error("报告生成器初始化失败")
            return False
        
        logger.info("系统初始化完成！")
        return True
    
    def _create_directories(self):
        """创建必要的目录"""
        directories = [
            FILE_PATHS['output_dir'],
            FILE_PATHS['vector_db_dir'],
            os.path.join(FILE_PATHS['output_dir'], 'reports'),
            os.path.join(FILE_PATHS['output_dir'], 'visualizations'),
            os.path.join(FILE_PATHS['output_dir'], 'exports')
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
            logger.info(f"创建目录: {directory}")
    
    def run_demo(self):
        """运行演示"""
        logger.info("开始运行系统演示")
        
        print("\n" + "="*60)
        print("🚀 航天质量风险管理智能体系统演示")
        print("="*60)
        
        # 1. 数据预处理演示
        print("\n1. 数据预处理演示")
        print("-" * 30)
        total_items = len(self.preprocessor.processed_data)
        print(f"✅ 成功处理 {total_items} 个风险项目")
        
        # 显示前3个风险项目
        for i, item in enumerate(self.preprocessor.processed_data[:3], 1):
            risk_name = item.get('风险项目', item.get('风险事件', '未知风险'))
            category = item.get('category', '未分类')
            print(f"   {i}. {risk_name} ({category})")
        
        # 2. 风险识别演示
        print("\n2. 风险识别演示")
        print("-" * 30)
        
        # FMEA分析演示
        component = "发动机"
        print(f"🔍 对'{component}'进行FMEA分析...")
        fmea_results = self.identification_engine.perform_fmea_analysis(component)
        if fmea_results:
            print(f"✅ 识别出 {len(fmea_results)} 个失效模式")
            for i, result in enumerate(fmea_results[:2], 1):
                print(f"   {i}. {result.failure_mode} (RPN: {result.rpn})")
        
        # 关键组件识别演示
        system = "推进系统"
        print(f"🎯 识别'{system}'的关键组件...")
        critical_components = self.identification_engine.identify_critical_components(system)
        if critical_components:
            print(f"✅ 识别出 {len(critical_components)} 个关键组件")
            for i, comp in enumerate(critical_components[:2], 1):
                print(f"   {i}. {comp['name']} (重要性: {comp['importance_score']:.2f})")
        
        # 3. 风险评估演示
        print("\n3. 风险评估演示")
        print("-" * 30)
        
        # 单组件评估
        component = "控制系统"
        print(f"📈 评估'{component}'的风险...")
        assessment_result = self.assessment_engine.assess_component_risk(component)
        print(f"✅ 风险评估完成")
        print(f"   风险分数: {assessment_result.risk_score:.3f}")
        print(f"   风险等级: {assessment_result.risk_level.value}")
        print(f"   置信度: {assessment_result.confidence:.3f}")
        
        # 批量评估
        components = ["发动机", "控制系统", "结构"]
        print(f"📊 批量评估 {len(components)} 个组件...")
        batch_results = self.assessment_engine.batch_risk_assessment(components)
        print(f"✅ 批量评估完成")
        for result in batch_results:
            print(f"   {result.component}: {result.risk_level.value} ({result.risk_score:.3f})")
        
        # 4. 风险应对演示
        print("\n4. 风险应对演示")
        print("-" * 30)
        
        risk_desc = "发动机涡轮泵故障"
        risk_level = assessment_result.risk_level
        print(f"🛡️ 为'{risk_desc}'生成应对建议...")
        response_measures = self.response_engine.recommend_response_measures(risk_desc, risk_level)
        if response_measures:
            print(f"✅ 生成 {len(response_measures)} 个应对建议")
            for i, measure in enumerate(response_measures[:3], 1):
                print(f"   {i}. {measure.title}")
                print(f"      策略: {measure.strategy.value}, 优先级: {measure.priority}")
        
        # 5. 报告生成演示
        print("\n5. 报告生成演示")
        print("-" * 30)
        
        print("📋 生成综合风险报告...")
        try:
            # 生成HTML报告
            html_report = self.report_generator.generate_comprehensive_report('html')
            print(f"✅ HTML报告: {html_report}")
            
            # 生成JSON报告
            json_report = self.report_generator.generate_comprehensive_report('json')
            print(f"✅ JSON报告: {json_report}")
            
            # 生成可视化图表
            viz_report = self.report_generator.generate_risk_visualization()
            print(f"✅ 可视化图表: {viz_report}")
            
        except Exception as e:
            print(f"❌ 报告生成失败: {e}")
        
        print("\n" + "="*60)
        print("🎉 系统演示完成！")
        print("="*60)
        
        # 启动Web界面提示
        print("\n💡 启动Web界面:")
        print("   运行命令: streamlit run app.py")
        print("   然后在浏览器中访问: http://localhost:8501")
    
    def run_web_interface(self):
        """启动Web界面"""
        logger.info("启动Web界面")
        
        try:
            import streamlit.web.cli as stcli
            import sys
            
            # 设置streamlit参数
            sys.argv = ["streamlit", "run", "app.py", "--server.port=8501"]
            stcli.main()
            
        except ImportError:
            logger.error("Streamlit未安装，请运行: pip install streamlit")
            print("请手动运行: streamlit run app.py")
        except Exception as e:
            logger.error(f"启动Web界面失败: {e}")
            print("请手动运行: streamlit run app.py")
    
    def run_interactive_query(self):
        """运行交互式查询"""
        logger.info("启动交互式查询模式")
        
        print("\n" + "="*50)
        print("🔍 交互式风险查询")
        print("="*50)
        print("输入 'quit' 或 'exit' 退出")
        print("-" * 50)
        
        while True:
            try:
                query = input("\n请输入查询内容: ").strip()
                
                if query.lower() in ['quit', 'exit', '退出']:
                    print("👋 再见！")
                    break
                
                if not query:
                    continue
                
                print(f"\n🔍 搜索: {query}")
                results = self.preprocessor.search_similar_risks(query, top_k=3)
                
                if results:
                    print(f"✅ 找到 {len(results)} 个相关风险:")
                    for i, result in enumerate(results, 1):
                        risk_name = result.get('风险项目', result.get('风险事件', '未知风险'))
                        category = result.get('category', '未分类')
                        similarity = result.get('similarity_score', 0)
                        
                        print(f"\n{i}. {risk_name}")
                        print(f"   类别: {category}")
                        print(f"   相似度: {similarity:.3f}")
                        
                        if result.get('风险应对措施'):
                            print(f"   应对措施: {result['风险应对措施'][:100]}...")
                else:
                    print("❌ 未找到相关风险信息")
                    
            except KeyboardInterrupt:
                print("\n👋 再见！")
                break
            except Exception as e:
                print(f"❌ 查询出错: {e}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='航天质量风险管理智能体')
    parser.add_argument('--mode', choices=['demo', 'web', 'query'], default='demo',
                       help='运行模式: demo(演示), web(Web界面), query(交互查询)')
    parser.add_argument('--init-only', action='store_true',
                       help='仅初始化系统，不运行演示')
    
    args = parser.parse_args()
    
    # 创建系统实例
    system = RiskManagementSystem()
    
    # 初始化系统
    if not system.initialize_system():
        logger.error("系统初始化失败")
        sys.exit(1)
    
    if args.init_only:
        logger.info("系统初始化完成，退出")
        return
    
    # 根据模式运行
    if args.mode == 'demo':
        system.run_demo()
    elif args.mode == 'web':
        system.run_web_interface()
    elif args.mode == 'query':
        system.run_interactive_query()

if __name__ == "__main__":
    main()
