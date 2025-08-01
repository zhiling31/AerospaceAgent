"""
航天质量风险管理智能体配置文件
"""

import os
from typing import Dict, Any

# 大语言模型配置
LLM_CONFIG = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
    'api_key': os.getenv('DASHSCOPE_API_KEY', ''),  # 从环境变量获取API密钥
    'generate_cfg': {
        'top_p': 0.8
    }
}

# 嵌入模型配置
EMBEDDING_CONFIG = {
    'model_name': 'sentence-transformers/all-MiniLM-L6-v2',
    'device': 'cpu',
    'normalize_embeddings': True
}

# 向量数据库配置
VECTOR_DB_CONFIG = {
    'index_type': 'faiss',
    'dimension': 384,  # all-MiniLM-L6-v2的向量维度
    'similarity_metric': 'cosine',
    'index_path': './data/vector_index'
}

# 风险矩阵配置
RISK_MATRIX_CONFIG = {
    'probability_levels': {
        'a': {'name': '极少', 'value': 1, 'description': '几乎不可能发生'},
        'b': {'name': '很少', 'value': 2, 'description': '不太可能发生'},
        'c': {'name': '偶尔', 'value': 3, 'description': '可能发生'},
        'd': {'name': '可能', 'value': 4, 'description': '很可能发生'},
        'e': {'name': '频繁', 'value': 5, 'description': '几乎肯定发生'}
    },
    'severity_levels': {
        'A': {'name': '轻微', 'value': 1, 'description': '轻微影响'},
        'B': {'name': '较小', 'value': 2, 'description': '较小影响'},
        'C': {'name': '中等', 'value': 3, 'description': '中等影响'},
        'D': {'name': '严重', 'value': 4, 'description': '严重影响'},
        'E': {'name': '灾难性', 'value': 5, 'description': '灾难性影响'}
    },
    'risk_levels': {
        'low': {'color': 'green', 'range': [1, 6]},
        'medium': {'color': 'yellow', 'range': [7, 12]},
        'high': {'color': 'orange', 'range': [13, 18]},
        'critical': {'color': 'red', 'range': [19, 25]}
    }
}

# 风险分类配置
RISK_CATEGORIES = {
    '火箭总体技术风险': {
        'description': '涉及火箭整体设计、性能指标、系统集成等方面的风险',
        'keywords': ['总体', '系统集成', '运载能力', '指标实现', '飞行时序', '发射流程']
    },
    '箭体结构风险': {
        'description': '涉及火箭结构强度、刚度、材料等方面的风险',
        'keywords': ['结构', '强度', '刚度', '材料', '连接', '分离', '载荷']
    },
    '控制系统风险': {
        'description': '涉及火箭制导、导航、控制等方面的风险',
        'keywords': ['控制', '制导', '导航', '姿态', '稳定', '电磁兼容']
    },
    '典型单机产品风险': {
        'description': '涉及发动机、阀门、传感器等单机产品的风险',
        'keywords': ['发动机', '阀门', '传感器', '单机', '仪器', '设备']
    },
    '元器件风险': {
        'description': '涉及电子元器件、材料元件等的风险',
        'keywords': ['元器件', '电子', '芯片', '电路', '器件']
    }
}

# 文件路径配置
FILE_PATHS = {
    'risk_md': '../Risk.md',
    'rocket_image': '../Rocket.png',
    'data_dir': './data',
    'output_dir': './output',
    'logs_dir': './logs',
    'vector_db_dir': './data/vector_index',
    'processed_data_dir': './data/processed'
}

# MCP服务器配置
MCP_CONFIG = {
    'host': 'localhost',
    'port': 8000,
    'tools': {
        'fmea': {'enabled': True, 'endpoint': '/tools/fmea'},
        'fta': {'enabled': True, 'endpoint': '/tools/fta'},
        'pra': {'enabled': True, 'endpoint': '/tools/pra'},
        'bayes': {'enabled': True, 'endpoint': '/tools/bayes'},
        'rag_search': {'enabled': True, 'endpoint': '/tools/rag_search'},
        'report_generator': {'enabled': True, 'endpoint': '/tools/report'}
    }
}

# 创建必要的目录
def create_directories():
    """创建必要的目录结构"""
    dirs = [
        FILE_PATHS['data_dir'],
        FILE_PATHS['output_dir'],
        FILE_PATHS['logs_dir'],
        os.path.join(FILE_PATHS['data_dir'], 'processed'),
        os.path.join(FILE_PATHS['data_dir'], 'vector_index'),
        os.path.join(FILE_PATHS['output_dir'], 'reports'),
        os.path.join(FILE_PATHS['output_dir'], 'visualizations')
    ]
    
    for dir_path in dirs:
        os.makedirs(dir_path, exist_ok=True)

if __name__ == "__main__":
    create_directories()
    print("配置文件加载完成，目录结构已创建")
