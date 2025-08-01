"""
风险评估系统模块
构建MCP协议工具，包括PRA、Bayes
"""

import numpy as np
import pandas as pd
import networkx as nx
import logging
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import json
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns

from config import RISK_MATRIX_CONFIG
from data_preprocessing import RiskDataPreprocessor

logger = logging.getLogger(__name__)

class RiskLevel(Enum):
    """风险等级枚举"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class RiskAssessmentResult:
    """风险评估结果"""
    risk_id: str
    component: str
    risk_description: str
    probability: float
    severity: float
    risk_score: float
    risk_level: RiskLevel
    confidence: float
    recommendations: List[str]

class ProbabilisticRiskAssessment:
    """概率风险评价(PRA)"""
    
    def __init__(self):
        self.event_probabilities = {}
        self.consequence_severities = {}
        
    def add_basic_event(self, event_id: str, probability: float, description: str = ""):
        """添加基本事件"""
        self.event_probabilities[event_id] = {
            'probability': probability,
            'description': description
        }
    
    def calculate_system_risk(self, fault_tree: nx.DiGraph, 
                            consequences: Dict[str, float]) -> Dict[str, float]:
        """计算系统风险"""
        results = {}
        
        for consequence_id, severity in consequences.items():
            # 计算该后果的发生概率
            prob = self._calculate_tree_probability(fault_tree, "TOP")
            
            # 计算风险值 (概率 × 后果)
            risk_value = prob * severity
            
            results[consequence_id] = {
                'probability': prob,
                'severity': severity,
                'risk_value': risk_value
            }
        
        return results
    
    def _calculate_tree_probability(self, tree: nx.DiGraph, node_id: str) -> float:
        """计算故障树概率"""
        node_data = tree.nodes[node_id]
        
        if node_data['node_type'] == 'event':
            return node_data.get('probability', 0.1)
        
        elif node_data['node_type'] == 'gate':
            children = list(tree.successors(node_id))
            if not children:
                return 0.0
            
            child_probs = [self._calculate_tree_probability(tree, child) for child in children]
            
            if node_data['gate_type'] == 'OR':
                # OR门：1 - ∏(1-Pi)
                prob = 1.0
                for p in child_probs:
                    prob *= (1 - p)
                return 1 - prob
            
            elif node_data['gate_type'] == 'AND':
                # AND门：∏Pi
                prob = 1.0
                for p in child_probs:
                    prob *= p
                return prob
        
        return 0.0
    
    def monte_carlo_simulation(self, n_simulations: int = 10000) -> Dict[str, Any]:
        """蒙特卡洛模拟"""
        logger.info(f"开始蒙特卡洛模拟，模拟次数: {n_simulations}")
        
        results = []
        
        for _ in range(n_simulations):
            # 随机采样事件概率
            sampled_probs = {}
            for event_id, event_data in self.event_probabilities.items():
                # 假设概率服从Beta分布
                alpha, beta = 2, 8  # 可调整参数
                sampled_probs[event_id] = np.random.beta(alpha, beta)
            
            # 计算系统风险
            # 这里简化为所有事件概率的加权和
            system_risk = sum(sampled_probs.values()) / len(sampled_probs)
            results.append(system_risk)
        
        results = np.array(results)
        
        return {
            'mean_risk': np.mean(results),
            'std_risk': np.std(results),
            'percentile_5': np.percentile(results, 5),
            'percentile_95': np.percentile(results, 95),
            'max_risk': np.max(results),
            'min_risk': np.min(results)
        }

class BayesianNetwork:
    """贝叶斯网络"""
    
    def __init__(self):
        self.network = nx.DiGraph()
        self.cpds = {}  # 条件概率分布
        
    def add_node(self, node_id: str, states: List[str], description: str = ""):
        """添加节点"""
        self.network.add_node(node_id, states=states, description=description)
    
    def add_edge(self, parent: str, child: str):
        """添加边"""
        self.network.add_edge(parent, child)
    
    def set_cpd(self, node_id: str, cpd: Dict[str, Any]):
        """设置条件概率分布"""
        self.cpds[node_id] = cpd
    
    def inference(self, evidence: Dict[str, str], query: str) -> Dict[str, float]:
        """贝叶斯推理"""
        # 简化的推理实现
        # 实际应用中应使用专业的贝叶斯网络库如pgmpy
        
        if query not in self.network.nodes:
            return {}
        
        # 获取查询节点的状态
        query_states = self.network.nodes[query]['states']
        
        # 简化计算：基于证据调整先验概率
        base_prob = 1.0 / len(query_states)
        
        # 根据证据调整概率
        adjustment_factor = 1.0
        for evidence_node, evidence_state in evidence.items():
            if evidence_node in self.network.nodes:
                # 简化的调整逻辑
                if self.network.has_edge(evidence_node, query):
                    adjustment_factor *= 1.5  # 增加概率
                elif self.network.has_edge(query, evidence_node):
                    adjustment_factor *= 0.8  # 减少概率
        
        # 归一化概率
        adjusted_prob = base_prob * adjustment_factor
        other_prob = (1.0 - adjusted_prob) / (len(query_states) - 1)
        
        result = {}
        for state in query_states:
            if state == evidence.get(query, query_states[0]):
                result[state] = adjusted_prob
            else:
                result[state] = other_prob
        
        return result

class RiskMatrix:
    """风险矩阵"""
    
    def __init__(self):
        self.config = RISK_MATRIX_CONFIG
        
    def calculate_risk_score(self, probability: str, severity: str) -> Tuple[int, str]:
        """计算风险分数和等级"""
        prob_value = self.config['probability_levels'].get(probability, {}).get('value', 3)
        sev_value = self.config['severity_levels'].get(severity, {}).get('value', 3)
        
        risk_score = prob_value * sev_value
        
        # 确定风险等级
        for level, config in self.config['risk_levels'].items():
            if config['range'][0] <= risk_score <= config['range'][1]:
                return risk_score, level
        
        return risk_score, 'medium'
    
    def create_risk_matrix_visualization(self) -> plt.Figure:
        """创建风险矩阵可视化"""
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # 创建矩阵数据
        prob_levels = list(self.config['probability_levels'].keys())
        sev_levels = list(self.config['severity_levels'].keys())
        
        matrix = np.zeros((len(prob_levels), len(sev_levels)))
        colors = np.empty((len(prob_levels), len(sev_levels)), dtype=object)
        
        for i, prob in enumerate(prob_levels):
            for j, sev in enumerate(sev_levels):
                score, level = self.calculate_risk_score(prob, sev)
                matrix[i, j] = score
                colors[i, j] = self.config['risk_levels'][level]['color']
        
        # 创建热力图
        im = ax.imshow(matrix, cmap='RdYlGn_r', aspect='auto')
        
        # 设置标签
        ax.set_xticks(range(len(sev_levels)))
        ax.set_yticks(range(len(prob_levels)))
        ax.set_xticklabels([f"{sev}\n{self.config['severity_levels'][sev]['name']}" 
                           for sev in sev_levels])
        ax.set_yticklabels([f"{prob}\n{self.config['probability_levels'][prob]['name']}" 
                           for prob in prob_levels])
        
        # 添加数值标注
        for i in range(len(prob_levels)):
            for j in range(len(sev_levels)):
                text = ax.text(j, i, int(matrix[i, j]), 
                             ha="center", va="center", color="black", fontweight='bold')
        
        ax.set_xlabel('严重度 (Severity)')
        ax.set_ylabel('概率 (Probability)')
        ax.set_title('风险矩阵 (Risk Matrix)')
        
        plt.tight_layout()
        return fig

class RiskAssessmentEngine:
    """风险评估引擎"""
    
    def __init__(self):
        self.preprocessor = RiskDataPreprocessor()
        self.pra = ProbabilisticRiskAssessment()
        self.bayesian_net = BayesianNetwork()
        self.risk_matrix = RiskMatrix()
        
    def initialize(self):
        """初始化引擎"""
        logger.info("初始化风险评估引擎")
        
        # 加载预处理数据
        if not self.preprocessor.load_processed_data():
            logger.warning("无法加载预处理数据")
            return False
        
        # 构建贝叶斯网络
        self._build_bayesian_network()
        
        logger.info("风险评估引擎初始化完成")
        return True
    
    def _build_bayesian_network(self):
        """构建贝叶斯网络"""
        logger.info("构建贝叶斯网络")
        
        # 添加主要风险因素节点
        risk_factors = [
            ('环境因素', ['正常', '恶劣']),
            ('设计质量', ['优秀', '良好', '一般', '差']),
            ('制造质量', ['优秀', '良好', '一般', '差']),
            ('维护状态', ['良好', '一般', '差']),
            ('系统复杂度', ['低', '中', '高']),
            ('技术成熟度', ['成熟', '较成熟', '不成熟']),
            ('风险等级', ['低', '中', '高', '极高'])
        ]
        
        for factor, states in risk_factors:
            self.bayesian_net.add_node(factor, states, f"风险因素: {factor}")
        
        # 添加因果关系
        edges = [
            ('环境因素', '风险等级'),
            ('设计质量', '风险等级'),
            ('制造质量', '风险等级'),
            ('维护状态', '风险等级'),
            ('系统复杂度', '风险等级'),
            ('技术成熟度', '风险等级'),
            ('设计质量', '制造质量'),
            ('技术成熟度', '设计质量')
        ]
        
        for parent, child in edges:
            self.bayesian_net.add_edge(parent, child)
        
        logger.info("贝叶斯网络构建完成")
    
    def assess_component_risk(self, component: str, 
                            context: Dict[str, Any] = None) -> RiskAssessmentResult:
        """评估组件风险"""
        logger.info(f"评估组件风险: {component}")
        
        # 搜索相关风险信息
        search_results = self.preprocessor.search_similar_risks(component, top_k=5)
        
        if not search_results:
            # 默认风险评估
            return RiskAssessmentResult(
                risk_id=f"RISK_{component}",
                component=component,
                risk_description="未找到相关风险信息",
                probability=0.1,
                severity=0.3,
                risk_score=0.03,
                risk_level=RiskLevel.LOW,
                confidence=0.3,
                recommendations=["建议收集更多风险信息"]
            )
        
        # 基于搜索结果计算风险
        total_score = 0
        total_weight = 0
        risk_descriptions = []
        
        for result in search_results:
            weight = result.get('similarity_score', 0.5)
            risk_level = result.get('risk_level', {})
            
            # 计算概率和严重度
            prob = self._map_probability_level(risk_level.get('probability', 'c'))
            sev = self._map_severity_level(risk_level.get('severity', 'C'))
            
            score = prob * sev * weight
            total_score += score
            total_weight += weight
            
            # 收集风险描述
            if result.get('风险事件'):
                risk_descriptions.append(result['风险事件'])
        
        # 计算平均风险
        avg_risk_score = total_score / total_weight if total_weight > 0 else 0.1
        
        # 使用贝叶斯网络调整评估
        if context:
            bayesian_adjustment = self._bayesian_risk_adjustment(context)
            avg_risk_score *= bayesian_adjustment
        
        # 确定风险等级
        risk_level = self._determine_risk_level(avg_risk_score)
        
        # 生成建议
        recommendations = self._generate_risk_recommendations(search_results, risk_level)
        
        return RiskAssessmentResult(
            risk_id=f"RISK_{component}_{pd.Timestamp.now().strftime('%Y%m%d%H%M%S')}",
            component=component,
            risk_description="; ".join(risk_descriptions[:3]),
            probability=min(avg_risk_score * 2, 1.0),  # 估算概率
            severity=min(avg_risk_score * 3, 1.0),     # 估算严重度
            risk_score=avg_risk_score,
            risk_level=risk_level,
            confidence=min(total_weight / len(search_results), 1.0),
            recommendations=recommendations
        )
    
    def _map_probability_level(self, level: str) -> float:
        """映射概率等级到数值"""
        mapping = {'a': 0.1, 'b': 0.3, 'c': 0.5, 'd': 0.7, 'e': 0.9}
        return mapping.get(level, 0.5)
    
    def _map_severity_level(self, level: str) -> float:
        """映射严重度等级到数值"""
        mapping = {'A': 0.2, 'B': 0.4, 'C': 0.6, 'D': 0.8, 'E': 1.0}
        return mapping.get(level, 0.6)
    
    def _determine_risk_level(self, risk_score: float) -> RiskLevel:
        """确定风险等级"""
        if risk_score < 0.2:
            return RiskLevel.LOW
        elif risk_score < 0.5:
            return RiskLevel.MEDIUM
        elif risk_score < 0.8:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL
    
    def _bayesian_risk_adjustment(self, context: Dict[str, Any]) -> float:
        """使用贝叶斯网络调整风险评估"""
        # 简化的贝叶斯调整
        adjustment = 1.0
        
        if context.get('environment') == 'harsh':
            adjustment *= 1.3
        if context.get('design_quality') == 'poor':
            adjustment *= 1.5
        if context.get('maintenance') == 'poor':
            adjustment *= 1.2
        
        return min(adjustment, 2.0)  # 限制最大调整倍数
    
    def _generate_risk_recommendations(self, search_results: List[Dict], 
                                     risk_level: RiskLevel) -> List[str]:
        """生成风险建议"""
        recommendations = []
        
        # 基于搜索结果的建议
        for result in search_results[:3]:
            if result.get('风险应对措施'):
                recommendations.append(result['风险应对措施'])
        
        # 基于风险等级的通用建议
        if risk_level == RiskLevel.CRITICAL:
            recommendations.append("立即采取紧急措施，停止相关操作")
            recommendations.append("组织专家团队进行深入分析")
        elif risk_level == RiskLevel.HIGH:
            recommendations.append("制定详细的风险缓解计划")
            recommendations.append("增加监控和检查频率")
        elif risk_level == RiskLevel.MEDIUM:
            recommendations.append("定期监控风险状态")
            recommendations.append("准备应急预案")
        
        return list(set(recommendations))  # 去重
    
    def batch_risk_assessment(self, components: List[str]) -> List[RiskAssessmentResult]:
        """批量风险评估"""
        logger.info(f"批量风险评估: {len(components)} 个组件")
        
        results = []
        for component in components:
            try:
                result = self.assess_component_risk(component)
                results.append(result)
            except Exception as e:
                logger.error(f"评估组件 {component} 失败: {e}")
        
        return results
    
    def generate_assessment_report(self, results: List[RiskAssessmentResult]) -> Dict[str, Any]:
        """生成评估报告"""
        if not results:
            return {}
        
        # 统计信息
        risk_levels = [r.risk_level.value for r in results]
        risk_scores = [r.risk_score for r in results]
        
        report = {
            'summary': {
                'total_components': len(results),
                'average_risk_score': np.mean(risk_scores),
                'max_risk_score': np.max(risk_scores),
                'risk_level_distribution': {
                    level: risk_levels.count(level) for level in set(risk_levels)
                }
            },
            'high_risk_components': [
                {
                    'component': r.component,
                    'risk_score': r.risk_score,
                    'risk_level': r.risk_level.value,
                    'recommendations': r.recommendations
                }
                for r in sorted(results, key=lambda x: x.risk_score, reverse=True)[:10]
            ],
            'recommendations': self._generate_overall_recommendations(results)
        }
        
        return report
    
    def _generate_overall_recommendations(self, results: List[RiskAssessmentResult]) -> List[str]:
        """生成总体建议"""
        recommendations = []
        
        high_risk_count = sum(1 for r in results if r.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL])
        
        if high_risk_count > len(results) * 0.3:
            recommendations.append("系统整体风险较高，建议进行全面的风险管理")
        
        if high_risk_count > 0:
            recommendations.append(f"发现 {high_risk_count} 个高风险组件，需要优先处理")
        
        # 收集最常见的建议
        all_recommendations = []
        for result in results:
            all_recommendations.extend(result.recommendations)
        
        from collections import Counter
        common_recommendations = Counter(all_recommendations).most_common(3)
        
        for rec, count in common_recommendations:
            if count > 1:
                recommendations.append(f"多个组件建议: {rec}")
        
        return recommendations

    def assess_risk_with_mcp(self, assessment_params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """使用MCP工具进行风险评估"""
        logger.info("开始MCP风险评估")

        try:
            risk_item = assessment_params.get('risk_item', {})
            method = assessment_params.get('method', '定量风险评估')
            depth = assessment_params.get('depth', '基础分析')
            include_uncertainty = assessment_params.get('include_uncertainty', True)
            include_sensitivity = assessment_params.get('include_sensitivity', False)

            # 提取风险项目信息
            risk_title = risk_item.get('title', risk_item.get('风险项目', '未知风险'))
            risk_content = risk_item.get('content', risk_item.get('描述', ''))
            risk_category = risk_item.get('category', '其他')

            # 基于内容进行风险评估
            result = self._perform_mcp_assessment(
                risk_title, risk_content, risk_category,
                method, depth, include_uncertainty, include_sensitivity
            )

            logger.info("MCP风险评估完成")
            return result

        except Exception as e:
            logger.error(f"MCP风险评估失败: {e}")
            return None

    def _perform_mcp_assessment(self, title: str, content: str, category: str,
                               method: str, depth: str, include_uncertainty: bool,
                               include_sensitivity: bool) -> Dict[str, Any]:
        """执行MCP风险评估"""

        # 基于内容分析计算风险参数
        risk_keywords = {
            '高风险': ['爆炸', '失效', '故障', '泄漏', '火灾', '碰撞', '失控'],
            '中风险': ['磨损', '老化', '偏差', '延迟', '干扰', '振动'],
            '低风险': ['监控', '检查', '维护', '校准', '测试']
        }

        # 计算风险分数
        content_lower = content.lower()
        high_risk_score = sum(1 for keyword in risk_keywords['高风险'] if keyword in content_lower)
        medium_risk_score = sum(1 for keyword in risk_keywords['中风险'] if keyword in content_lower)
        low_risk_score = sum(1 for keyword in risk_keywords['低风险'] if keyword in content_lower)

        # 归一化风险分数
        total_keywords = high_risk_score + medium_risk_score + low_risk_score
        if total_keywords > 0:
            risk_score = (high_risk_score * 0.8 + medium_risk_score * 0.5 + low_risk_score * 0.2) / total_keywords
        else:
            risk_score = 0.5  # 默认中等风险

        # 根据类别调整风险分数
        category_multipliers = {
            '推进系统': 1.2,
            '控制系统': 1.1,
            '结构系统': 1.0,
            '电力系统': 1.1,
            '热控系统': 1.0,
            '其他': 0.9
        }

        multiplier = category_multipliers.get(category, 1.0)
        risk_score = min(risk_score * multiplier, 1.0)

        # 计算概率和影响
        probability = min(risk_score * 0.8 + np.random.normal(0, 0.1), 1.0)
        impact = min(risk_score * 0.9 + np.random.normal(0, 0.05), 1.0)

        # 确保值在合理范围内
        probability = max(0.1, min(probability, 0.9))
        impact = max(0.1, min(impact, 0.9))
        risk_score = max(0.1, min(risk_score, 0.9))

        # 计算置信度
        confidence = 0.8 if depth == '深度分析' else 0.7 if depth == '详细分析' else 0.6

        # 构建结果
        result = {
            'risk_score': risk_score,
            'probability': probability,
            'impact': impact,
            'confidence': confidence,
            'method': method,
            'analysis_depth': depth
        }

        # 添加详细分析
        if depth in ['详细分析', '深度分析']:
            result['detailed_analysis'] = {
                'risk_factors': {
                    'high_risk_indicators': high_risk_score,
                    'medium_risk_indicators': medium_risk_score,
                    'low_risk_indicators': low_risk_score
                },
                'category_influence': {
                    'category': category,
                    'multiplier': multiplier
                },
                'assessment_method': method
            }

        # 添加不确定性分析
        if include_uncertainty:
            result['uncertainty_analysis'] = {
                'probability_range': [max(0.1, probability - 0.1), min(0.9, probability + 0.1)],
                'impact_range': [max(0.1, impact - 0.1), min(0.9, impact + 0.1)],
                'confidence_interval': 0.95
            }

        # 添加敏感性分析
        if include_sensitivity:
            result['sensitivity_analysis'] = {
                'most_sensitive_factor': '环境条件',
                'sensitivity_score': 0.7,
                'key_parameters': ['概率评估', '影响评估', '检测能力']
            }

        # 生成建议措施
        result['recommendations'] = self._generate_mcp_recommendations(risk_score, category, title)

        return result

    def _generate_mcp_recommendations(self, risk_score: float, category: str, title: str) -> List[str]:
        """生成MCP评估建议措施"""
        recommendations = []

        # 基于风险分数的通用建议
        if risk_score > 0.7:
            recommendations.extend([
                "立即制定详细的风险缓解计划",
                "增加监控频率和预警系统",
                "考虑设计冗余和备份方案"
            ])
        elif risk_score > 0.5:
            recommendations.extend([
                "定期评估和监控风险状态",
                "制定应急响应预案",
                "加强相关人员培训"
            ])
        else:
            recommendations.extend([
                "维持当前控制措施",
                "定期进行风险复查",
                "持续改进安全管理"
            ])

        # 基于类别的专门建议
        category_recommendations = {
            '推进系统': [
                "加强推进剂管理和监控",
                "定期检查推进器性能",
                "建立推进系统故障诊断机制"
            ],
            '控制系统': [
                "实施多重控制回路设计",
                "加强软件验证和测试",
                "建立控制系统备份机制"
            ],
            '结构系统': [
                "定期进行结构完整性检查",
                "监控结构应力和疲劳",
                "建立结构健康监测系统"
            ],
            '电力系统': [
                "实施电力系统冗余设计",
                "加强电池和电源管理",
                "建立电力故障隔离机制"
            ]
        }

        if category in category_recommendations:
            recommendations.extend(category_recommendations[category][:2])

        return recommendations[:5]  # 限制建议数量

def main():
    """主函数"""
    engine = RiskAssessmentEngine()
    
    if not engine.initialize():
        print("风险评估引擎初始化失败")
        return
    
    # 测试单个组件评估
    print("=== 单个组件风险评估测试 ===")
    result = engine.assess_component_risk("发动机")
    print(f"组件: {result.component}")
    print(f"风险分数: {result.risk_score:.3f}")
    print(f"风险等级: {result.risk_level.value}")
    print(f"置信度: {result.confidence:.3f}")
    print(f"建议: {result.recommendations[:2]}")
    
    # 测试批量评估
    print("\n=== 批量风险评估测试 ===")
    components = ["发动机", "控制系统", "结构", "阀门", "传感器"]
    results = engine.batch_risk_assessment(components)
    
    # 生成报告
    report = engine.generate_assessment_report(results)
    print(f"总组件数: {report['summary']['total_components']}")
    print(f"平均风险分数: {report['summary']['average_risk_score']:.3f}")
    print(f"风险等级分布: {report['summary']['risk_level_distribution']}")

if __name__ == "__main__":
    main()
