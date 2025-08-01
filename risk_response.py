"""
风险应对推荐系统模块
构建MCP协议工具，包括RAG检索等
"""

import logging
import json
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from collections import defaultdict, Counter

from data_preprocessing import RiskDataPreprocessor
from risk_assessment import RiskAssessmentResult, RiskLevel

logger = logging.getLogger(__name__)

class ResponseStrategy(Enum):
    """风险应对策略枚举"""
    AVOID = "规避"      # 风险规避
    MITIGATE = "缓解"   # 风险缓解
    TRANSFER = "转移"   # 风险转移
    ACCEPT = "接受"     # 风险接受

class ResponseType(Enum):
    """应对措施类型枚举"""
    PREVENTIVE = "预防性"    # 预防性措施
    CORRECTIVE = "纠正性"    # 纠正性措施
    DETECTIVE = "检测性"     # 检测性措施
    EMERGENCY = "应急性"     # 应急性措施

@dataclass
class ResponseMeasure:
    """风险应对措施"""
    measure_id: str
    title: str
    description: str
    strategy: ResponseStrategy
    response_type: ResponseType
    effectiveness: float  # 有效性评分 (0-1)
    cost: float          # 成本评分 (0-1)
    feasibility: float   # 可行性评分 (0-1)
    priority: int        # 优先级 (1-5)
    implementation_time: str  # 实施时间
    responsible_party: str    # 责任方
    success_criteria: List[str]  # 成功标准
    related_risks: List[str]     # 相关风险

@dataclass
class ResponsePlan:
    """风险应对计划"""
    plan_id: str
    target_risk: str
    risk_level: RiskLevel
    selected_measures: List[ResponseMeasure]
    total_cost: float
    expected_effectiveness: float
    implementation_timeline: Dict[str, str]
    monitoring_plan: Dict[str, Any]
    contingency_plan: List[str]

class RiskResponseEngine:
    """风险应对推荐引擎"""
    
    def __init__(self):
        self.preprocessor = RiskDataPreprocessor()
        self.response_database = []
        self.strategy_templates = {}
        self.effectiveness_model = None
        
    def initialize(self):
        """初始化引擎"""
        logger.info("初始化风险应对推荐引擎")
        
        # 加载预处理数据
        if not self.preprocessor.load_processed_data():
            logger.warning("无法加载预处理数据")
            return False
        
        # 构建应对措施数据库
        self._build_response_database()
        
        # 初始化策略模板
        self._initialize_strategy_templates()
        
        logger.info("风险应对推荐引擎初始化完成")
        return True
    
    def _build_response_database(self):
        """构建应对措施数据库"""
        logger.info("构建风险应对措施数据库")
        
        measure_id = 0
        
        for item in self.preprocessor.processed_data:
            # 提取应对措施
            measures_text = item.get('风险应对措施', '')
            if measures_text and measures_text != '':
                measures = self._parse_response_measures(measures_text, item, measure_id)
                self.response_database.extend(measures)
                measure_id += len(measures)
        
        logger.info(f"应对措施数据库构建完成，包含 {len(self.response_database)} 个措施")
    
    def _parse_response_measures(self, measures_text: str, risk_item: Dict[str, Any], 
                                start_id: int) -> List[ResponseMeasure]:
        """解析应对措施文本"""
        measures = []
        
        # 分割措施（通过分号、句号等分割）
        import re
        measure_texts = re.split(r'[;；。]', measures_text)
        
        for i, measure_text in enumerate(measure_texts):
            measure_text = measure_text.strip()
            if not measure_text:
                continue
            
            # 分析措施类型和策略
            strategy = self._classify_strategy(measure_text)
            response_type = self._classify_response_type(measure_text)
            
            # 评估有效性、成本、可行性
            effectiveness = self._estimate_effectiveness(measure_text, risk_item)
            cost = self._estimate_cost(measure_text)
            feasibility = self._estimate_feasibility(measure_text)
            
            # 确定优先级
            priority = self._calculate_priority(effectiveness, cost, feasibility)
            
            measure = ResponseMeasure(
                measure_id=f"RM_{start_id + i:04d}",
                title=measure_text[:50] + "..." if len(measure_text) > 50 else measure_text,
                description=measure_text,
                strategy=strategy,
                response_type=response_type,
                effectiveness=effectiveness,
                cost=cost,
                feasibility=feasibility,
                priority=priority,
                implementation_time=self._estimate_implementation_time(measure_text),
                responsible_party=self._identify_responsible_party(measure_text),
                success_criteria=self._generate_success_criteria(measure_text),
                related_risks=[risk_item.get('风险项目', '')]
            )
            
            measures.append(measure)
        
        return measures
    
    def _classify_strategy(self, measure_text: str) -> ResponseStrategy:
        """分类应对策略"""
        text_lower = measure_text.lower()
        
        # 规避关键词
        avoid_keywords = ['避免', '规避', '取消', '停止', '不采用', '更换方案']
        if any(keyword in text_lower for keyword in avoid_keywords):
            return ResponseStrategy.AVOID
        
        # 转移关键词
        transfer_keywords = ['保险', '外包', '转移', '分包', '委托']
        if any(keyword in text_lower for keyword in transfer_keywords):
            return ResponseStrategy.TRANSFER
        
        # 接受关键词
        accept_keywords = ['接受', '监控', '观察', '容忍']
        if any(keyword in text_lower for keyword in accept_keywords):
            return ResponseStrategy.ACCEPT
        
        # 默认为缓解
        return ResponseStrategy.MITIGATE
    
    def _classify_response_type(self, measure_text: str) -> ResponseType:
        """分类应对措施类型"""
        text_lower = measure_text.lower()
        
        # 预防性关键词
        preventive_keywords = ['预防', '设计', '培训', '规范', '标准', '改进']
        if any(keyword in text_lower for keyword in preventive_keywords):
            return ResponseType.PREVENTIVE
        
        # 检测性关键词
        detective_keywords = ['检测', '监控', '检查', '测试', '验证', '审查']
        if any(keyword in text_lower for keyword in detective_keywords):
            return ResponseType.DETECTIVE
        
        # 应急性关键词
        emergency_keywords = ['应急', '紧急', '立即', '快速', '临时']
        if any(keyword in text_lower for keyword in emergency_keywords):
            return ResponseType.EMERGENCY
        
        # 默认为纠正性
        return ResponseType.CORRECTIVE
    
    def _estimate_effectiveness(self, measure_text: str, risk_item: Dict[str, Any]) -> float:
        """估算措施有效性"""
        # 基于关键词和风险等级估算
        base_effectiveness = 0.6
        
        # 高效关键词
        high_eff_keywords = ['充分', '全面', '严格', '彻底', '完善']
        if any(keyword in measure_text for keyword in high_eff_keywords):
            base_effectiveness += 0.2
        
        # 根据风险等级调整
        risk_level = risk_item.get('risk_level', {}).get('level', 'medium')
        if risk_level == 'critical':
            base_effectiveness += 0.1
        
        return min(base_effectiveness, 1.0)
    
    def _estimate_cost(self, measure_text: str) -> float:
        """估算措施成本"""
        # 基于关键词估算成本
        base_cost = 0.5
        
        # 高成本关键词
        high_cost_keywords = ['重新设计', '更换', '增加', '建设', '购买', '开发']
        if any(keyword in measure_text for keyword in high_cost_keywords):
            base_cost += 0.3
        
        # 低成本关键词
        low_cost_keywords = ['调整', '优化', '改进', '培训', '检查']
        if any(keyword in measure_text for keyword in low_cost_keywords):
            base_cost -= 0.2
        
        return max(0.1, min(base_cost, 1.0))
    
    def _estimate_feasibility(self, measure_text: str) -> float:
        """估算措施可行性"""
        # 基于关键词估算可行性
        base_feasibility = 0.7
        
        # 低可行性关键词
        low_feas_keywords = ['重新设计', '全面更换', '彻底改造']
        if any(keyword in measure_text for keyword in low_feas_keywords):
            base_feasibility -= 0.3
        
        # 高可行性关键词
        high_feas_keywords = ['调整', '改进', '加强', '完善']
        if any(keyword in measure_text for keyword in high_feas_keywords):
            base_feasibility += 0.2
        
        return max(0.1, min(base_feasibility, 1.0))
    
    def _calculate_priority(self, effectiveness: float, cost: float, feasibility: float) -> int:
        """计算优先级"""
        # 综合评分：有效性权重0.5，成本权重0.3（成本越低越好），可行性权重0.2
        score = effectiveness * 0.5 + (1 - cost) * 0.3 + feasibility * 0.2
        
        if score >= 0.8:
            return 1  # 最高优先级
        elif score >= 0.6:
            return 2
        elif score >= 0.4:
            return 3
        elif score >= 0.2:
            return 4
        else:
            return 5  # 最低优先级
    
    def _estimate_implementation_time(self, measure_text: str) -> str:
        """估算实施时间"""
        text_lower = measure_text.lower()
        
        if any(keyword in text_lower for keyword in ['立即', '紧急', '马上']):
            return "立即"
        elif any(keyword in text_lower for keyword in ['短期', '快速', '尽快']):
            return "1-3个月"
        elif any(keyword in text_lower for keyword in ['重新设计', '开发', '建设']):
            return "6-12个月"
        else:
            return "3-6个月"
    
    def _identify_responsible_party(self, measure_text: str) -> str:
        """识别责任方"""
        text_lower = measure_text.lower()
        
        if any(keyword in text_lower for keyword in ['设计', '方案']):
            return "设计部门"
        elif any(keyword in text_lower for keyword in ['生产', '制造', '工艺']):
            return "生产部门"
        elif any(keyword in text_lower for keyword in ['试验', '测试', '验证']):
            return "试验部门"
        elif any(keyword in text_lower for keyword in ['质量', '检查', '审查']):
            return "质量部门"
        else:
            return "相关部门"
    
    def _generate_success_criteria(self, measure_text: str) -> List[str]:
        """生成成功标准"""
        criteria = []
        
        if '试验' in measure_text or '测试' in measure_text:
            criteria.append("试验/测试通过")
        if '设计' in measure_text:
            criteria.append("设计方案通过评审")
        if '培训' in measure_text:
            criteria.append("培训完成率达到100%")
        if '检查' in measure_text:
            criteria.append("检查发现问题得到解决")
        
        if not criteria:
            criteria.append("措施实施完成")
        
        return criteria
    
    def _initialize_strategy_templates(self):
        """初始化策略模板"""
        self.strategy_templates = {
            RiskLevel.CRITICAL: {
                'primary_strategy': ResponseStrategy.AVOID,
                'backup_strategies': [ResponseStrategy.MITIGATE, ResponseStrategy.TRANSFER],
                'required_types': [ResponseType.EMERGENCY, ResponseType.PREVENTIVE],
                'max_cost': 1.0,
                'min_effectiveness': 0.8
            },
            RiskLevel.HIGH: {
                'primary_strategy': ResponseStrategy.MITIGATE,
                'backup_strategies': [ResponseStrategy.AVOID, ResponseStrategy.TRANSFER],
                'required_types': [ResponseType.PREVENTIVE, ResponseType.CORRECTIVE],
                'max_cost': 0.8,
                'min_effectiveness': 0.6
            },
            RiskLevel.MEDIUM: {
                'primary_strategy': ResponseStrategy.MITIGATE,
                'backup_strategies': [ResponseStrategy.ACCEPT, ResponseStrategy.TRANSFER],
                'required_types': [ResponseType.PREVENTIVE, ResponseType.DETECTIVE],
                'max_cost': 0.6,
                'min_effectiveness': 0.4
            },
            RiskLevel.LOW: {
                'primary_strategy': ResponseStrategy.ACCEPT,
                'backup_strategies': [ResponseStrategy.MITIGATE],
                'required_types': [ResponseType.DETECTIVE],
                'max_cost': 0.4,
                'min_effectiveness': 0.3
            }
        }
    
    def recommend_response_measures(self, risk_description: str, 
                                  risk_level: RiskLevel,
                                  constraints: Dict[str, Any] = None) -> List[ResponseMeasure]:
        """推荐风险应对措施"""
        logger.info(f"推荐风险应对措施: {risk_description}, 风险等级: {risk_level.value}")
        
        # 获取策略模板
        template = self.strategy_templates.get(risk_level, self.strategy_templates[RiskLevel.MEDIUM])
        
        # 搜索相似风险的应对措施
        search_results = self.preprocessor.search_similar_risks(risk_description, top_k=10)
        
        # 从数据库中筛选相关措施
        relevant_measures = []
        
        for measure in self.response_database:
            # 检查是否与搜索结果相关
            is_relevant = False
            for result in search_results:
                if any(risk in measure.related_risks for risk in [result.get('风险项目', '')]):
                    is_relevant = True
                    break
            
            if is_relevant:
                relevant_measures.append(measure)
        
        # 如果没有找到相关措施，使用向量搜索
        if not relevant_measures:
            relevant_measures = self._search_measures_by_similarity(risk_description)
        
        # 根据模板筛选和排序措施
        filtered_measures = self._filter_measures_by_template(relevant_measures, template, constraints)
        
        # 按优先级和有效性排序
        filtered_measures.sort(key=lambda m: (m.priority, -m.effectiveness))
        
        logger.info(f"推荐了 {len(filtered_measures)} 个应对措施")
        return filtered_measures[:10]  # 返回前10个措施
    
    def _search_measures_by_similarity(self, risk_description: str) -> List[ResponseMeasure]:
        """通过相似度搜索措施"""
        # 简化实现：基于关键词匹配
        keywords = risk_description.lower().split()
        relevant_measures = []
        
        for measure in self.response_database:
            measure_text = measure.description.lower()
            similarity_score = sum(1 for keyword in keywords if keyword in measure_text)
            
            if similarity_score > 0:
                relevant_measures.append(measure)
        
        return relevant_measures
    
    def _filter_measures_by_template(self, measures: List[ResponseMeasure], 
                                   template: Dict[str, Any],
                                   constraints: Dict[str, Any] = None) -> List[ResponseMeasure]:
        """根据模板筛选措施"""
        filtered = []
        
        for measure in measures:
            # 检查策略匹配
            if (measure.strategy == template['primary_strategy'] or 
                measure.strategy in template['backup_strategies']):
                
                # 检查有效性要求
                if measure.effectiveness >= template['min_effectiveness']:
                    
                    # 检查成本约束
                    if measure.cost <= template['max_cost']:
                        
                        # 检查用户约束
                        if self._check_user_constraints(measure, constraints):
                            filtered.append(measure)
        
        return filtered
    
    def _check_user_constraints(self, measure: ResponseMeasure, 
                              constraints: Dict[str, Any] = None) -> bool:
        """检查用户约束"""
        if not constraints:
            return True
        
        # 检查成本约束
        if 'max_cost' in constraints and measure.cost > constraints['max_cost']:
            return False
        
        # 检查时间约束
        if 'max_time' in constraints:
            time_mapping = {"立即": 0, "1-3个月": 3, "3-6个月": 6, "6-12个月": 12}
            measure_time = time_mapping.get(measure.implementation_time, 6)
            if measure_time > constraints['max_time']:
                return False
        
        # 检查责任方约束
        if 'preferred_party' in constraints:
            if measure.responsible_party != constraints['preferred_party']:
                return False
        
        return True
    
    def create_response_plan(self, risk_description: str, risk_level: RiskLevel,
                           selected_measures: List[ResponseMeasure] = None,
                           constraints: Dict[str, Any] = None) -> ResponsePlan:
        """创建风险应对计划"""
        logger.info(f"创建风险应对计划: {risk_description}")
        
        # 如果没有提供措施，自动推荐
        if not selected_measures:
            selected_measures = self.recommend_response_measures(
                risk_description, risk_level, constraints
            )[:5]  # 选择前5个措施
        
        # 计算总成本和预期有效性
        total_cost = sum(measure.cost for measure in selected_measures) / len(selected_measures)
        expected_effectiveness = 1 - np.prod([1 - measure.effectiveness for measure in selected_measures])
        
        # 创建实施时间表
        timeline = self._create_implementation_timeline(selected_measures)
        
        # 创建监控计划
        monitoring_plan = self._create_monitoring_plan(selected_measures, risk_level)
        
        # 创建应急计划
        contingency_plan = self._create_contingency_plan(risk_description, risk_level)
        
        plan = ResponsePlan(
            plan_id=f"RP_{pd.Timestamp.now().strftime('%Y%m%d%H%M%S')}",
            target_risk=risk_description,
            risk_level=risk_level,
            selected_measures=selected_measures,
            total_cost=total_cost,
            expected_effectiveness=expected_effectiveness,
            implementation_timeline=timeline,
            monitoring_plan=monitoring_plan,
            contingency_plan=contingency_plan
        )
        
        logger.info("风险应对计划创建完成")
        return plan
    
    def _create_implementation_timeline(self, measures: List[ResponseMeasure]) -> Dict[str, str]:
        """创建实施时间表"""
        timeline = {}
        
        # 按优先级和实施时间排序
        sorted_measures = sorted(measures, key=lambda m: (m.priority, m.implementation_time))
        
        current_phase = 1
        for measure in sorted_measures:
            phase_name = f"阶段{current_phase}"
            timeline[phase_name] = {
                'measures': [measure.title],
                'duration': measure.implementation_time,
                'responsible': measure.responsible_party
            }
            current_phase += 1
        
        return timeline
    
    def _create_monitoring_plan(self, measures: List[ResponseMeasure], 
                              risk_level: RiskLevel) -> Dict[str, Any]:
        """创建监控计划"""
        # 根据风险等级确定监控频率
        frequency_mapping = {
            RiskLevel.CRITICAL: "每日",
            RiskLevel.HIGH: "每周",
            RiskLevel.MEDIUM: "每月",
            RiskLevel.LOW: "每季度"
        }
        
        monitoring_plan = {
            'frequency': frequency_mapping[risk_level],
            'indicators': [],
            'responsible_party': "风险管理部门",
            'reporting_format': "风险监控报告"
        }
        
        # 收集监控指标
        for measure in measures:
            monitoring_plan['indicators'].extend(measure.success_criteria)
        
        # 去重
        monitoring_plan['indicators'] = list(set(monitoring_plan['indicators']))
        
        return monitoring_plan
    
    def _create_contingency_plan(self, risk_description: str, 
                               risk_level: RiskLevel) -> List[str]:
        """创建应急计划"""
        contingency_actions = []
        
        if risk_level in [RiskLevel.CRITICAL, RiskLevel.HIGH]:
            contingency_actions.extend([
                "立即启动应急响应程序",
                "通知相关管理层和专家团队",
                "暂停相关操作直到风险得到控制"
            ])
        
        contingency_actions.extend([
            "重新评估风险状态",
            "调整应对措施",
            "加强监控频率"
        ])
        
        return contingency_actions
    
    def evaluate_plan_effectiveness(self, plan: ResponsePlan, 
                                  actual_results: Dict[str, Any] = None) -> Dict[str, Any]:
        """评估计划有效性"""
        evaluation = {
            'plan_id': plan.plan_id,
            'predicted_effectiveness': plan.expected_effectiveness,
            'actual_effectiveness': None,
            'cost_efficiency': None,
            'implementation_success': None,
            'lessons_learned': []
        }
        
        if actual_results:
            # 计算实际有效性
            if 'risk_reduction' in actual_results:
                evaluation['actual_effectiveness'] = actual_results['risk_reduction']
            
            # 计算成本效率
            if 'actual_cost' in actual_results:
                evaluation['cost_efficiency'] = (
                    evaluation['actual_effectiveness'] / actual_results['actual_cost']
                    if actual_results['actual_cost'] > 0 else 0
                )
            
            # 评估实施成功率
            if 'completed_measures' in actual_results:
                total_measures = len(plan.selected_measures)
                completed = actual_results['completed_measures']
                evaluation['implementation_success'] = completed / total_measures
        
        return evaluation

def main():
    """主函数"""
    engine = RiskResponseEngine()
    
    if not engine.initialize():
        print("风险应对推荐引擎初始化失败")
        return
    
    # 测试推荐功能
    print("=== 风险应对措施推荐测试 ===")
    risk_desc = "发动机涡轮泵故障"
    risk_level = RiskLevel.HIGH
    
    measures = engine.recommend_response_measures(risk_desc, risk_level)
    print(f"风险: {risk_desc}")
    print(f"风险等级: {risk_level.value}")
    print(f"推荐措施数量: {len(measures)}")
    
    for i, measure in enumerate(measures[:3], 1):
        print(f"\n{i}. {measure.title}")
        print(f"   策略: {measure.strategy.value}")
        print(f"   类型: {measure.response_type.value}")
        print(f"   有效性: {measure.effectiveness:.2f}")
        print(f"   成本: {measure.cost:.2f}")
        print(f"   优先级: {measure.priority}")
    
    # 测试应对计划创建
    print("\n=== 风险应对计划创建测试 ===")
    plan = engine.create_response_plan(risk_desc, risk_level, measures[:3])
    print(f"计划ID: {plan.plan_id}")
    print(f"预期有效性: {plan.expected_effectiveness:.2f}")
    print(f"总成本: {plan.total_cost:.2f}")
    print(f"实施阶段数: {len(plan.implementation_timeline)}")

if __name__ == "__main__":
    main()
