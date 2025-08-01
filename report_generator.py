"""
风险分类报告生成模块
构建MCP协议工具（report），自动生成结构化风险清单
"""

import os
import json
import logging
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass, asdict
import base64
from io import BytesIO

from config import RISK_CATEGORIES, RISK_MATRIX_CONFIG, FILE_PATHS
from data_preprocessing import RiskDataPreprocessor
from risk_assessment import RiskAssessmentEngine, RiskAssessmentResult
from risk_response import RiskResponseEngine, ResponsePlan

logger = logging.getLogger(__name__)

@dataclass
class RiskItem:
    """风险项目数据结构"""
    risk_id: str
    name: str
    category: str
    factors: List[str]  # 风险因素(产生原因)
    content: str        # 具体内容及影响
    probability: str    # 概率等级
    severity: str       # 严重度等级
    risk_level: str     # 风险等级
    measures: List[str] # 处置措施
    priority: int       # 优先级

class RiskReportGenerator:
    """风险报告生成器"""
    
    def __init__(self):
        self.preprocessor = RiskDataPreprocessor()
        self.assessment_engine = RiskAssessmentEngine()
        self.response_engine = RiskResponseEngine()
        self.risk_data = {}
        
    def initialize(self):
        """初始化报告生成器"""
        logger.info("初始化风险报告生成器")
        
        # 初始化各个引擎
        if not self.preprocessor.load_processed_data():
            logger.warning("无法加载预处理数据")
            return False
        
        if not self.assessment_engine.initialize():
            logger.warning("风险评估引擎初始化失败")
            return False
        
        if not self.response_engine.initialize():
            logger.warning("风险应对引擎初始化失败")
            return False
        
        # 处理风险数据
        self._process_risk_data()
        
        logger.info("风险报告生成器初始化完成")
        return True
    
    def _process_risk_data(self):
        """处理风险数据"""
        logger.info("处理风险数据")
        
        # 按类别组织风险数据
        for category in RISK_CATEGORIES.keys():
            self.risk_data[category] = []
        
        # 处理每个风险项目
        for item in self.preprocessor.processed_data:
            if item.get('type') == 'table':
                risk_item = self._convert_to_risk_item(item)
                if risk_item:
                    category = risk_item.category
                    if category in self.risk_data:
                        self.risk_data[category].append(risk_item)
                    else:
                        # 如果分类不在预定义类别中，归入"其他风险"
                        if "其他风险" not in self.risk_data:
                            self.risk_data["其他风险"] = []
                        self.risk_data["其他风险"].append(risk_item)
        
        logger.info(f"处理完成，共 {sum(len(risks) for risks in self.risk_data.values())} 个风险项目")
    
    def _convert_to_risk_item(self, item: Dict[str, Any]) -> Optional[RiskItem]:
        """转换为风险项目对象"""
        try:
            # 提取基本信息
            risk_id = f"RISK_{item.get('序号', 'UNK')}"
            name = item.get('风险项目', item.get('风险事件', '未知风险'))
            category = item.get('category', '其他风险')
            
            # 提取风险因素
            factors = []
            cause = item.get('产生原因', '')
            if cause:
                factors = [cause]
            
            # 提取具体内容
            content = item.get('具体风险内容及影响', '')
            
            # 提取风险等级信息
            risk_level_info = item.get('risk_level', {})
            probability = risk_level_info.get('probability', 'c')
            severity = risk_level_info.get('severity', 'C')
            risk_level = risk_level_info.get('level', 'medium')
            
            # 提取处置措施
            measures = []
            measure_text = item.get('风险应对措施', '')
            if measure_text:
                # 简单分割措施
                measures = [m.strip() for m in measure_text.split(';') if m.strip()]
            
            # 计算优先级
            priority = self._calculate_priority(probability, severity)
            
            return RiskItem(
                risk_id=risk_id,
                name=name,
                category=category,
                factors=factors,
                content=content,
                probability=probability,
                severity=severity,
                risk_level=risk_level,
                measures=measures,
                priority=priority
            )
            
        except Exception as e:
            logger.warning(f"转换风险项目失败: {e}")
            return None
    
    def _calculate_priority(self, probability: str, severity: str) -> int:
        """计算优先级"""
        prob_values = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
        sev_values = {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5}
        
        prob_val = prob_values.get(probability, 3)
        sev_val = sev_values.get(severity, 3)
        
        risk_score = prob_val * sev_val
        
        # 转换为优先级 (1-5，1为最高优先级)
        if risk_score >= 20:
            return 1
        elif risk_score >= 15:
            return 2
        elif risk_score >= 10:
            return 3
        elif risk_score >= 5:
            return 4
        else:
            return 5
    
    def generate_comprehensive_report(self, output_format: str = 'html') -> str:
        """生成综合风险报告"""
        logger.info(f"生成综合风险报告，格式: {output_format}")
        
        # 准备报告数据
        report_data = {
            'metadata': {
                'title': '航天质量风险管理综合报告',
                'generated_time': datetime.now().isoformat(),
                'total_risks': sum(len(risks) for risks in self.risk_data.values()),
                'categories': list(self.risk_data.keys())
            },
            'summary': self._generate_summary(),
            'categories': {},
            'risk_matrix': self._generate_risk_matrix_data(),
            'recommendations': self._generate_overall_recommendations()
        }
        
        # 为每个类别生成详细信息
        for category, risks in self.risk_data.items():
            if risks:  # 只处理有风险的类别
                report_data['categories'][category] = self._generate_category_report(category, risks)
        
        # 根据格式生成报告
        if output_format.lower() == 'html':
            return self._generate_html_report(report_data)
        elif output_format.lower() == 'json':
            return self._generate_json_report(report_data)
        elif output_format.lower() == 'excel':
            return self._generate_excel_report(report_data)
        else:
            raise ValueError(f"不支持的输出格式: {output_format}")
    
    def _generate_summary(self) -> Dict[str, Any]:
        """生成摘要信息"""
        summary = {
            'total_risks': 0,
            'risk_level_distribution': {'low': 0, 'medium': 0, 'high': 0, 'critical': 0},
            'category_distribution': {},
            'priority_distribution': {1: 0, 2: 0, 3: 0, 4: 0, 5: 0},
            'top_risks': []
        }
        
        all_risks = []
        for category, risks in self.risk_data.items():
            summary['category_distribution'][category] = len(risks)
            all_risks.extend(risks)
        
        summary['total_risks'] = len(all_risks)
        
        # 统计风险等级分布
        for risk in all_risks:
            summary['risk_level_distribution'][risk.risk_level] += 1
            summary['priority_distribution'][risk.priority] += 1
        
        # 获取高优先级风险
        high_priority_risks = sorted(all_risks, key=lambda r: r.priority)[:10]
        summary['top_risks'] = [
            {
                'name': risk.name,
                'category': risk.category,
                'risk_level': risk.risk_level,
                'priority': risk.priority
            }
            for risk in high_priority_risks
        ]
        
        return summary
    
    def _generate_category_report(self, category: str, risks: List[RiskItem]) -> Dict[str, Any]:
        """生成类别报告"""
        category_report = {
            'category_name': category,
            'description': RISK_CATEGORIES.get(category, {}).get('description', ''),
            'total_count': len(risks),
            'risk_level_distribution': {'low': 0, 'medium': 0, 'high': 0, 'critical': 0},
            'risks': []
        }
        
        # 统计风险等级分布
        for risk in risks:
            category_report['risk_level_distribution'][risk.risk_level] += 1
        
        # 按优先级排序风险
        sorted_risks = sorted(risks, key=lambda r: r.priority)
        
        # 转换为字典格式
        for risk in sorted_risks:
            risk_dict = asdict(risk)
            # 添加风险矩阵可视化信息
            risk_dict['matrix_position'] = self._get_matrix_position(risk.probability, risk.severity)
            category_report['risks'].append(risk_dict)
        
        return category_report
    
    def _get_matrix_position(self, probability: str, severity: str) -> Dict[str, Any]:
        """获取风险矩阵位置信息"""
        prob_config = RISK_MATRIX_CONFIG['probability_levels'].get(probability, {})
        sev_config = RISK_MATRIX_CONFIG['severity_levels'].get(severity, {})
        
        prob_value = prob_config.get('value', 3)
        sev_value = sev_config.get('value', 3)
        risk_score = prob_value * sev_value
        
        # 确定颜色
        color = 'yellow'  # 默认
        for level, config in RISK_MATRIX_CONFIG['risk_levels'].items():
            if config['range'][0] <= risk_score <= config['range'][1]:
                color = config['color']
                break
        
        return {
            'probability_value': prob_value,
            'severity_value': sev_value,
            'risk_score': risk_score,
            'color': color,
            'probability_name': prob_config.get('name', '偶尔'),
            'severity_name': sev_config.get('name', '中等')
        }
    
    def _generate_risk_matrix_data(self) -> Dict[str, Any]:
        """生成风险矩阵数据"""
        matrix_data = {
            'config': RISK_MATRIX_CONFIG,
            'risk_distribution': {}
        }
        
        # 统计各个位置的风险数量
        for category, risks in self.risk_data.items():
            for risk in risks:
                pos = self._get_matrix_position(risk.probability, risk.severity)
                key = f"{pos['probability_value']},{pos['severity_value']}"
                
                if key not in matrix_data['risk_distribution']:
                    matrix_data['risk_distribution'][key] = {
                        'count': 0,
                        'risks': [],
                        'color': pos['color']
                    }
                
                matrix_data['risk_distribution'][key]['count'] += 1
                matrix_data['risk_distribution'][key]['risks'].append({
                    'name': risk.name,
                    'category': risk.category
                })
        
        return matrix_data
    
    def _generate_overall_recommendations(self) -> List[str]:
        """生成总体建议"""
        recommendations = []
        
        # 统计高风险项目
        all_risks = []
        for risks in self.risk_data.values():
            all_risks.extend(risks)
        
        high_risk_count = sum(1 for risk in all_risks if risk.risk_level in ['high', 'critical'])
        critical_risk_count = sum(1 for risk in all_risks if risk.risk_level == 'critical')
        
        if critical_risk_count > 0:
            recommendations.append(f"发现 {critical_risk_count} 个极高风险项目，需要立即采取措施")
        
        if high_risk_count > len(all_risks) * 0.2:
            recommendations.append("高风险项目比例较高，建议加强风险管理")
        
        # 分析风险集中的类别
        category_risk_scores = {}
        for category, risks in self.risk_data.items():
            if risks:
                avg_priority = sum(risk.priority for risk in risks) / len(risks)
                category_risk_scores[category] = avg_priority
        
        if category_risk_scores:
            highest_risk_category = min(category_risk_scores.items(), key=lambda x: x[1])
            recommendations.append(f"'{highest_risk_category[0]}'类别风险最为突出，建议重点关注")
        
        # 通用建议
        recommendations.extend([
            "建议建立定期风险评估机制",
            "加强风险监控和预警系统",
            "完善风险应对预案和流程",
            "提高风险管理人员专业能力"
        ])
        
        return recommendations
    
    def _generate_html_report(self, report_data: Dict[str, Any]) -> str:
        """生成HTML格式报告"""
        html_template = """
        <!DOCTYPE html>
        <html lang="zh-CN">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{title}</title>
            <style>
                body {{ font-family: 'Microsoft YaHei', Arial, sans-serif; margin: 20px; }}
                .header {{ text-align: center; margin-bottom: 30px; }}
                .summary {{ background-color: #f5f5f5; padding: 20px; border-radius: 5px; margin-bottom: 30px; }}
                .category {{ margin-bottom: 40px; }}
                .category h2 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
                .risk-item {{ border: 1px solid #ddd; margin: 10px 0; padding: 15px; border-radius: 5px; }}
                .risk-high {{ border-left: 5px solid #e74c3c; }}
                .risk-medium {{ border-left: 5px solid #f39c12; }}
                .risk-low {{ border-left: 5px solid #27ae60; }}
                .risk-critical {{ border-left: 5px solid #8e44ad; }}
                .risk-matrix {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 2px; margin: 20px 0; }}
                .matrix-cell {{ border: 1px solid #ccc; padding: 10px; text-align: center; min-height: 40px; }}
                .matrix-header {{ background-color: #34495e; color: white; font-weight: bold; }}
                .matrix-green {{ background-color: #2ecc71; }}
                .matrix-yellow {{ background-color: #f1c40f; }}
                .matrix-orange {{ background-color: #e67e22; }}
                .matrix-red {{ background-color: #e74c3c; }}
                .recommendations {{ background-color: #ecf0f1; padding: 20px; border-radius: 5px; }}
                .chart-container {{ margin: 20px 0; text-align: center; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>{title}</h1>
                <p>生成时间: {generated_time}</p>
            </div>
            
            <div class="summary">
                <h2>摘要信息</h2>
                <p><strong>总风险项目数:</strong> {total_risks}</p>
                <p><strong>风险等级分布:</strong> 
                   极高: {critical_count}, 高: {high_count}, 中: {medium_count}, 低: {low_count}
                </p>
                <p><strong>类别分布:</strong> {category_dist}</p>
            </div>
            
            {risk_matrix_html}
            
            {categories_html}
            
            <div class="recommendations">
                <h2>总体建议</h2>
                <ul>
                    {recommendations_html}
                </ul>
            </div>
        </body>
        </html>
        """
        
        # 填充模板数据
        metadata = report_data['metadata']
        summary = report_data['summary']
        
        # 生成类别HTML
        categories_html = ""
        for category, category_data in report_data['categories'].items():
            categories_html += self._generate_category_html(category, category_data)
        
        # 生成风险矩阵HTML
        risk_matrix_html = self._generate_risk_matrix_html(report_data['risk_matrix'])
        
        # 生成建议HTML
        recommendations_html = "".join(f"<li>{rec}</li>" for rec in report_data['recommendations'])
        
        # 格式化类别分布
        category_dist = ", ".join(f"{k}: {v}" for k, v in summary['category_distribution'].items())
        
        html_content = html_template.format(
            title=metadata['title'],
            generated_time=metadata['generated_time'],
            total_risks=summary['total_risks'],
            critical_count=summary['risk_level_distribution']['critical'],
            high_count=summary['risk_level_distribution']['high'],
            medium_count=summary['risk_level_distribution']['medium'],
            low_count=summary['risk_level_distribution']['low'],
            category_dist=category_dist,
            risk_matrix_html=risk_matrix_html,
            categories_html=categories_html,
            recommendations_html=recommendations_html
        )
        
        # 保存HTML文件
        output_path = os.path.join(FILE_PATHS['output_dir'], 'reports', 'risk_report.html')
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"HTML报告已保存到: {output_path}")
        return output_path
    
    def _generate_category_html(self, category: str, category_data: Dict[str, Any]) -> str:
        """生成类别HTML"""
        html = f"""
        <div class="category">
            <h2>{category}</h2>
            <p>{category_data['description']}</p>
            <p><strong>风险项目数:</strong> {category_data['total_count']}</p>
            
        """
        
        for risk in category_data['risks'][:10]:  # 只显示前10个
            risk_class = f"risk-{risk['risk_level']}"
            html += f"""
            <div class="risk-item {risk_class}">
                <h4>{risk['name']}</h4>
                <p><strong>风险因素:</strong> {'; '.join(risk['factors'])}</p>
                <p><strong>具体内容:</strong> {risk['content']}</p>
                <p><strong>风险等级:</strong> {risk['risk_level']} 
                   (概率: {risk['probability']}, 严重度: {risk['severity']})</p>
                <p><strong>处置措施:</strong></p>
                <ul>
                    {''.join(f'<li>{measure}</li>' for measure in risk['measures'][:3])}
                </ul>
            </div>
            """
        
        html += "</div>"
        return html
    
    def _generate_risk_matrix_html(self, matrix_data: Dict[str, Any]) -> str:
        """生成风险矩阵HTML"""
        html = """
        <div class="chart-container">
            <h2>风险矩阵</h2>
            <div class="risk-matrix">
                <div class="matrix-cell matrix-header"></div>
                <div class="matrix-cell matrix-header">轻微(A)</div>
                <div class="matrix-cell matrix-header">较小(B)</div>
                <div class="matrix-cell matrix-header">中等(C)</div>
                <div class="matrix-cell matrix-header">严重(D)</div>
                <div class="matrix-cell matrix-header">灾难性(E)</div>
        """
        
        prob_levels = ['频繁(e)', '可能(d)', '偶尔(c)', '很少(b)', '极少(a)']
        
        for i, prob_level in enumerate(prob_levels, 1):
            html += f'<div class="matrix-cell matrix-header">{prob_level}</div>'
            
            for j in range(1, 6):
                key = f"{6-i},{j}"
                cell_data = matrix_data['risk_distribution'].get(key, {'count': 0, 'color': 'green'})
                color_class = f"matrix-{cell_data['color']}"
                
                html += f'<div class="matrix-cell {color_class}">{cell_data["count"]}</div>'
        
        html += """
            </div>
            <p>数字表示该风险等级的项目数量</p>
        </div>
        """
        
        return html
    
    def _generate_json_report(self, report_data: Dict[str, Any]) -> str:
        """生成JSON格式报告"""
        output_path = os.path.join(FILE_PATHS['output_dir'], 'reports', 'risk_report.json')
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"JSON报告已保存到: {output_path}")
        return output_path
    
    def _generate_excel_report(self, report_data: Dict[str, Any]) -> str:
        """生成Excel格式报告"""
        output_path = os.path.join(FILE_PATHS['output_dir'], 'reports', 'risk_report.xlsx')
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            # 摘要工作表
            summary_df = pd.DataFrame([report_data['summary']])
            summary_df.to_excel(writer, sheet_name='摘要', index=False)
            
            # 各类别工作表
            for category, category_data in report_data['categories'].items():
                if category_data['risks']:
                    risks_df = pd.DataFrame(category_data['risks'])
                    # 只保留主要列
                    main_columns = ['name', 'factors', 'content', 'probability', 'severity', 'risk_level', 'measures']
                    risks_df = risks_df[main_columns]
                    risks_df.to_excel(writer, sheet_name=category[:30], index=False)  # Excel工作表名称限制
        
        logger.info(f"Excel报告已保存到: {output_path}")
        return output_path
    
    def generate_risk_visualization(self) -> str:
        """生成风险可视化图表"""
        logger.info("生成风险可视化图表")
        
        # 准备数据
        all_risks = []
        for category, risks in self.risk_data.items():
            all_risks.extend(risks)
        
        if not all_risks:
            logger.warning("没有风险数据可供可视化")
            return ""
        
        # 创建子图
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('风险等级分布', '类别分布', '风险矩阵', '优先级分布'),
            specs=[[{"type": "pie"}, {"type": "bar"}],
                   [{"type": "heatmap"}, {"type": "bar"}]]
        )
        
        # 1. 风险等级分布饼图
        risk_levels = [risk.risk_level for risk in all_risks]
        level_counts = pd.Series(risk_levels).value_counts()
        
        fig.add_trace(
            go.Pie(labels=level_counts.index, values=level_counts.values, name="风险等级"),
            row=1, col=1
        )
        
        # 2. 类别分布柱状图
        categories = [risk.category for risk in all_risks]
        category_counts = pd.Series(categories).value_counts()
        
        fig.add_trace(
            go.Bar(x=category_counts.index, y=category_counts.values, name="类别分布"),
            row=1, col=2
        )
        
        # 3. 风险矩阵热力图
        matrix_data = np.zeros((5, 5))
        for risk in all_risks:
            prob_val = {'a': 0, 'b': 1, 'c': 2, 'd': 3, 'e': 4}.get(risk.probability, 2)
            sev_val = {'A': 0, 'B': 1, 'C': 2, 'D': 3, 'E': 4}.get(risk.severity, 2)
            matrix_data[4-prob_val, sev_val] += 1
        
        fig.add_trace(
            go.Heatmap(
                z=matrix_data,
                x=['轻微', '较小', '中等', '严重', '灾难性'],
                y=['频繁', '可能', '偶尔', '很少', '极少'],
                colorscale='Reds',
                name="风险矩阵"
            ),
            row=2, col=1
        )
        
        # 4. 优先级分布
        priorities = [risk.priority for risk in all_risks]
        priority_counts = pd.Series(priorities).value_counts().sort_index()
        
        fig.add_trace(
            go.Bar(x=priority_counts.index, y=priority_counts.values, name="优先级分布"),
            row=2, col=2
        )
        
        # 更新布局
        fig.update_layout(
            title_text="航天质量风险管理可视化分析",
            showlegend=False,
            height=800
        )
        
        # 保存图表
        output_path = os.path.join(FILE_PATHS['output_dir'], 'visualizations', 'risk_visualization.html')
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        fig.write_html(output_path)
        
        logger.info(f"可视化图表已保存到: {output_path}")
        return output_path

def main():
    """主函数"""
    generator = RiskReportGenerator()
    
    if not generator.initialize():
        print("报告生成器初始化失败")
        return
    
    # 生成综合报告
    print("=== 生成综合风险报告 ===")
    
    # HTML报告
    html_path = generator.generate_comprehensive_report('html')
    print(f"HTML报告: {html_path}")
    
    # JSON报告
    json_path = generator.generate_comprehensive_report('json')
    print(f"JSON报告: {json_path}")
    
    # Excel报告
    excel_path = generator.generate_comprehensive_report('excel')
    print(f"Excel报告: {excel_path}")
    
    # 可视化图表
    viz_path = generator.generate_risk_visualization()
    print(f"可视化图表: {viz_path}")
    
    print("\n报告生成完成！")

if __name__ == "__main__":
    main()
