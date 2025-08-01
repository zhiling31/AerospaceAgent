"""
风险识别引擎模块
构建MCP协议工具，包括FMEA、FTA等
"""

import json
import logging
from typing import List, Dict, Any, Optional
import networkx as nx
import pandas as pd
from dataclasses import dataclass
from enum import Enum

from data_preprocessing import RiskDataPreprocessor
from config import RISK_CATEGORIES

logger = logging.getLogger(__name__)

class FailureMode(Enum):
    """失效模式枚举"""
    STRUCTURAL = "结构失效"
    FUNCTIONAL = "功能失效"
    PERFORMANCE = "性能失效"
    INTERFACE = "接口失效"
    ENVIRONMENTAL = "环境失效"

@dataclass
class FMEAItem:
    """FMEA分析项"""
    component: str  # 组件名称
    function: str  # 功能描述
    failure_mode: str  # 失效模式
    failure_cause: str  # 失效原因
    failure_effect: str  # 失效影响
    severity: int  # 严重度 (1-10)
    occurrence: int  # 发生频率 (1-10)
    detection: int  # 检测度 (1-10)
    rpn: int  # 风险优先数
    recommended_actions: List[str]  # 推荐措施

@dataclass
class FTANode:
    """故障树节点"""
    id: str
    name: str
    node_type: str  # 'event', 'gate'
    gate_type: Optional[str] = None  # 'AND', 'OR', 'NOT'
    probability: Optional[float] = None
    description: str = ""

class RiskIdentificationEngine:
    """风险识别引擎"""
    
    def __init__(self):
        self.preprocessor = RiskDataPreprocessor()
        self.fmea_database = []
        self.fta_trees = {}
        
    def initialize(self):
        """初始化引擎"""
        logger.info("初始化风险识别引擎")
        
        # 加载预处理数据
        if not self.preprocessor.load_processed_data():
            logger.warning("无法加载预处理数据，尝试重新处理")
            self.preprocessor.process_all()
        
        # 构建FMEA数据库
        self._build_fmea_database()
        
        logger.info("风险识别引擎初始化完成")
        return True
    
    def _build_fmea_database(self):
        """构建FMEA数据库"""
        logger.info("构建FMEA数据库")
        
        for item in self.preprocessor.processed_data:
            if item.get('type') == 'table' and '失效' in str(item):
                fmea_item = self._extract_fmea_from_risk_item(item)
                if fmea_item:
                    self.fmea_database.append(fmea_item)
        
        logger.info(f"FMEA数据库构建完成，包含 {len(self.fmea_database)} 个项目")
    
    def _extract_fmea_from_risk_item(self, risk_item: Dict[str, Any]) -> Optional[FMEAItem]:
        """从风险项目中提取FMEA信息"""
        try:
            # 提取组件信息
            component = risk_item.get('风险项目', risk_item.get('序号', '未知组件'))
            
            # 提取功能描述
            function = risk_item.get('具体风险内容及影响', '未知功能')
            
            # 提取失效模式
            failure_mode = risk_item.get('风险事件', '未知失效模式')
            
            # 提取失效原因
            failure_cause = risk_item.get('产生原因', '未知原因')
            
            # 提取失效影响
            failure_effect = risk_item.get('具体风险内容及影响', '未知影响')
            
            # 计算严重度、发生频率、检测度
            risk_level = risk_item.get('risk_level', {})
            severity = self._map_severity_to_score(risk_level.get('severity'))
            occurrence = self._map_probability_to_score(risk_level.get('probability'))
            detection = 5  # 默认检测度
            
            # 计算RPN
            rpn = severity * occurrence * detection
            
            # 提取推荐措施
            recommended_actions = []
            if risk_item.get('风险应对措施'):
                recommended_actions = [risk_item['风险应对措施']]
            
            return FMEAItem(
                component=component,
                function=function,
                failure_mode=failure_mode,
                failure_cause=failure_cause,
                failure_effect=failure_effect,
                severity=severity,
                occurrence=occurrence,
                detection=detection,
                rpn=rpn,
                recommended_actions=recommended_actions
            )
            
        except Exception as e:
            logger.warning(f"提取FMEA信息失败: {e}")
            return None
    
    def _map_severity_to_score(self, severity: Optional[str]) -> int:
        """将严重度等级映射为分数"""
        mapping = {'A': 2, 'B': 4, 'C': 6, 'D': 8, 'E': 10}
        return mapping.get(severity, 5)
    
    def _map_probability_to_score(self, probability: Optional[str]) -> int:
        """将概率等级映射为分数"""
        mapping = {'a': 2, 'b': 4, 'c': 6, 'd': 8, 'e': 10}
        return mapping.get(probability, 5)
    
    def perform_fmea_analysis(self, component: str, category: str = None) -> List[FMEAItem]:
        """执行FMEA分析"""
        logger.info(f"执行FMEA分析: 组件={component}, 分类={category}")
        
        results = []
        
        # 从数据库中查找相关项目
        for fmea_item in self.fmea_database:
            if component.lower() in fmea_item.component.lower():
                results.append(fmea_item)
        
        # 如果没有直接匹配，使用向量搜索
        if not results:
            search_results = self.preprocessor.search_similar_risks(
                f"{component} 失效模式", top_k=10
            )
            
            for item in search_results:
                fmea_item = self._extract_fmea_from_risk_item(item)
                if fmea_item:
                    results.append(fmea_item)
        
        # 按RPN排序
        results.sort(key=lambda x: x.rpn, reverse=True)
        
        logger.info(f"FMEA分析完成，找到 {len(results)} 个失效模式")
        return results
    
    def build_fault_tree(self, top_event: str, max_depth: int = 3) -> nx.DiGraph:
        """构建故障树"""
        logger.info(f"构建故障树: 顶事件={top_event}")
        
        # 创建有向图
        tree = nx.DiGraph()
        
        # 添加顶事件节点
        top_node = FTANode(
            id="TOP",
            name=top_event,
            node_type="event",
            description=f"顶事件: {top_event}"
        )
        tree.add_node("TOP", **top_node.__dict__)
        
        # 递归构建故障树
        self._build_tree_recursive(tree, "TOP", top_event, 0, max_depth)
        
        # 保存故障树
        self.fta_trees[top_event] = tree
        
        logger.info(f"故障树构建完成，包含 {tree.number_of_nodes()} 个节点")
        return tree
    
    def _build_tree_recursive(self, tree: nx.DiGraph, parent_id: str, 
                            event_name: str, depth: int, max_depth: int):
        """递归构建故障树"""
        if depth >= max_depth:
            return
        
        # 搜索相关的失效原因
        search_results = self.preprocessor.search_similar_risks(
            f"{event_name} 原因", top_k=5
        )
        
        if not search_results:
            return
        
        # 创建OR门（多个原因中任一个都可能导致事件）
        gate_id = f"{parent_id}_OR_{depth}"
        gate_node = FTANode(
            id=gate_id,
            name="OR门",
            node_type="gate",
            gate_type="OR",
            description=f"导致{event_name}的原因"
        )
        tree.add_node(gate_id, **gate_node.__dict__)
        tree.add_edge(parent_id, gate_id)
        
        # 添加子事件
        for i, result in enumerate(search_results):
            cause = result.get('产生原因', f'原因{i+1}')
            if cause and cause != '未知原因':
                child_id = f"{gate_id}_EVENT_{i}"
                child_node = FTANode(
                    id=child_id,
                    name=cause,
                    node_type="event",
                    probability=0.1,  # 默认概率
                    description=cause
                )
                tree.add_node(child_id, **child_node.__dict__)
                tree.add_edge(gate_id, child_id)
                
                # 递归构建下一层
                self._build_tree_recursive(tree, child_id, cause, depth + 1, max_depth)
    
    def calculate_fault_tree_probability(self, tree: nx.DiGraph, top_node: str = "TOP") -> float:
        """计算故障树顶事件概率"""
        def calculate_node_probability(node_id: str) -> float:
            node_data = tree.nodes[node_id]
            
            if node_data['node_type'] == 'event':
                return node_data.get('probability', 0.1)
            
            elif node_data['node_type'] == 'gate':
                children = list(tree.successors(node_id))
                if not children:
                    return 0.0
                
                child_probs = [calculate_node_probability(child) for child in children]
                
                if node_data['gate_type'] == 'OR':
                    # OR门：至少一个子事件发生
                    prob = 1.0
                    for p in child_probs:
                        prob *= (1 - p)
                    return 1 - prob
                
                elif node_data['gate_type'] == 'AND':
                    # AND门：所有子事件都发生
                    prob = 1.0
                    for p in child_probs:
                        prob *= p
                    return prob
                
                else:
                    return 0.0
            
            return 0.0
        
        return calculate_node_probability(top_node)
    
    def identify_critical_components(self, category: str = None) -> List[Dict[str, Any]]:
        """识别关键组件"""
        logger.info(f"识别关键组件: 分类={category}")
        
        component_risks = {}
        
        # 统计各组件的风险
        for item in self.preprocessor.processed_data:
            if category and item.get('category') != category:
                continue
            
            component = item.get('风险项目', '未知组件')
            risk_level = item.get('risk_level', {})
            
            if component not in component_risks:
                component_risks[component] = {
                    'component': component,
                    'total_risks': 0,
                    'high_risks': 0,
                    'critical_risks': 0,
                    'risk_score': 0
                }
            
            component_risks[component]['total_risks'] += 1
            
            level = risk_level.get('level', 'medium')
            if level == 'high':
                component_risks[component]['high_risks'] += 1
                component_risks[component]['risk_score'] += 3
            elif level == 'critical':
                component_risks[component]['critical_risks'] += 1
                component_risks[component]['risk_score'] += 5
            else:
                component_risks[component]['risk_score'] += 1
        
        # 排序并返回
        critical_components = sorted(
            component_risks.values(),
            key=lambda x: x['risk_score'],
            reverse=True
        )
        
        logger.info(f"识别出 {len(critical_components)} 个关键组件")
        return critical_components
    
    def generate_risk_identification_report(self, target: str, 
                                          analysis_type: str = "comprehensive") -> Dict[str, Any]:
        """生成风险识别报告"""
        logger.info(f"生成风险识别报告: 目标={target}, 类型={analysis_type}")
        
        report = {
            'target': target,
            'analysis_type': analysis_type,
            'timestamp': pd.Timestamp.now().isoformat(),
            'fmea_analysis': [],
            'fault_tree': None,
            'critical_components': [],
            'recommendations': []
        }
        
        if analysis_type in ['comprehensive', 'fmea']:
            # FMEA分析
            fmea_results = self.perform_fmea_analysis(target)
            report['fmea_analysis'] = [
                {
                    'component': item.component,
                    'failure_mode': item.failure_mode,
                    'failure_cause': item.failure_cause,
                    'failure_effect': item.failure_effect,
                    'rpn': item.rpn,
                    'recommended_actions': item.recommended_actions
                }
                for item in fmea_results[:10]  # 取前10个
            ]
        
        if analysis_type in ['comprehensive', 'fta']:
            # 故障树分析
            tree = self.build_fault_tree(f"{target}失效")
            top_prob = self.calculate_fault_tree_probability(tree)
            
            report['fault_tree'] = {
                'top_event': f"{target}失效",
                'top_probability': top_prob,
                'nodes_count': tree.number_of_nodes(),
                'edges_count': tree.number_of_edges()
            }
        
        if analysis_type in ['comprehensive', 'critical']:
            # 关键组件识别
            report['critical_components'] = self.identify_critical_components()[:10]
        
        # 生成建议
        report['recommendations'] = self._generate_recommendations(report)
        
        logger.info("风险识别报告生成完成")
        return report
    
    def _generate_recommendations(self, report: Dict[str, Any]) -> List[str]:
        """生成建议"""
        recommendations = []
        
        # 基于FMEA分析的建议
        if report['fmea_analysis']:
            high_rpn_items = [item for item in report['fmea_analysis'] if item['rpn'] > 100]
            if high_rpn_items:
                recommendations.append(f"发现 {len(high_rpn_items)} 个高RPN失效模式，建议优先处理")
        
        # 基于故障树的建议
        if report['fault_tree'] and report['fault_tree']['top_probability'] > 0.1:
            recommendations.append("顶事件发生概率较高，建议加强预防措施")
        
        # 基于关键组件的建议
        if report['critical_components']:
            top_component = report['critical_components'][0]
            recommendations.append(f"组件 '{top_component['component']}' 风险最高，建议重点关注")
        
        return recommendations

def main():
    """主函数"""
    engine = RiskIdentificationEngine()
    engine.initialize()
    
    # 测试FMEA分析
    print("=== FMEA分析测试 ===")
    fmea_results = engine.perform_fmea_analysis("发动机")
    for i, item in enumerate(fmea_results[:3], 1):
        print(f"{i}. 组件: {item.component}")
        print(f"   失效模式: {item.failure_mode}")
        print(f"   RPN: {item.rpn}")
        print()
    
    # 测试故障树分析
    print("=== 故障树分析测试 ===")
    tree = engine.build_fault_tree("发动机失效")
    prob = engine.calculate_fault_tree_probability(tree)
    print(f"故障树节点数: {tree.number_of_nodes()}")
    print(f"顶事件概率: {prob:.4f}")
    
    # 测试关键组件识别
    print("=== 关键组件识别测试 ===")
    critical_components = engine.identify_critical_components()
    for i, comp in enumerate(critical_components[:3], 1):
        print(f"{i}. {comp['component']}: 风险分数={comp['risk_score']}")

if __name__ == "__main__":
    main()
