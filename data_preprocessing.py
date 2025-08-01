"""
数据预处理模块
负责将Risk.md文件进行智能解析和向量化处理
"""

import os
import re
import json
import pickle
import logging
from typing import List, Dict, Any, Tuple
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
from bs4 import BeautifulSoup
import markdown

from config import EMBEDDING_CONFIG, VECTOR_DB_CONFIG, FILE_PATHS, RISK_CATEGORIES

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RiskDataPreprocessor:
    """风险数据预处理器"""
    
    def __init__(self):
        self.embedding_model = None
        self.vector_index = None
        self.processed_data = []
        self.metadata = []

    def initialize(self):
        """初始化数据预处理器"""
        try:
            # 初始化嵌入模型
            self.embedding_model = SentenceTransformer(
                EMBEDDING_CONFIG['model_name'],
                device=EMBEDDING_CONFIG['device']
            )
            logger.info("嵌入模型初始化成功")

            # 尝试加载已处理的数据
            if self.load_processed_data():
                logger.info("已加载预处理数据")
            else:
                logger.info("未找到预处理数据，需要重新处理")

            return True

        except Exception as e:
            logger.error(f"数据预处理器初始化失败: {e}")
            return False

    def process_risk_file(self, file_path: str) -> bool:
        """处理Risk.md文件"""
        try:
            logger.info(f"开始处理Risk.md文件: {file_path}")

            # 解析Risk.md文件
            risk_data = self.parse_risk_markdown(file_path)
            if not risk_data:
                logger.error("Risk.md文件解析失败")
                return False

            logger.info(f"解析出 {len(risk_data)} 个风险项目")

            # 创建向量嵌入
            embeddings = self.create_embeddings(risk_data)
            if embeddings is None:
                logger.error("向量嵌入创建失败")
                return False

            # 构建向量索引
            if not self.build_vector_index(embeddings, risk_data):
                logger.error("向量索引构建失败")
                return False

            # 保存处理结果
            if not self.save_processed_data():
                logger.error("处理结果保存失败")
                return False

            logger.info("Risk.md文件处理完成")
            return True

        except Exception as e:
            logger.error(f"处理Risk.md文件失败: {e}")
            return False
        
    def load_embedding_model(self):
        """加载嵌入模型"""
        try:
            logger.info(f"加载嵌入模型: {EMBEDDING_CONFIG['model_name']}")
            self.embedding_model = SentenceTransformer(
                EMBEDDING_CONFIG['model_name'],
                device=EMBEDDING_CONFIG['device']
            )
            logger.info("嵌入模型加载成功")
        except Exception as e:
            logger.error(f"嵌入模型加载失败: {e}")
            raise
    
    def parse_risk_markdown(self, file_path: str) -> List[Dict[str, Any]]:
        """解析Risk.md文件，提取结构化风险信息"""
        logger.info(f"开始解析风险知识库文件: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 将markdown转换为HTML以便解析
        html = markdown.markdown(content, extensions=['tables'])
        soup = BeautifulSoup(html, 'html.parser')
        
        risk_items = []
        
        # 解析表格数据
        tables = soup.find_all('table')
        for table_idx, table in enumerate(tables):
            rows = table.find_all('tr')
            if not rows:
                continue
                
            # 获取表头
            headers = [th.get_text().strip() for th in rows[0].find_all(['th', 'td'])]
            
            # 处理数据行
            for row_idx, row in enumerate(rows[1:], 1):
                cells = [td.get_text().strip() for td in row.find_all('td')]
                if len(cells) < len(headers):
                    continue
                
                # 创建风险项目字典
                risk_item = {}
                for i, header in enumerate(headers):
                    if i < len(cells):
                        risk_item[header] = cells[i]
                
                # 添加元数据
                risk_item['table_index'] = table_idx
                risk_item['row_index'] = row_idx
                risk_item['source'] = 'Risk.md'
                
                # 风险分类
                risk_item['category'] = self._classify_risk(risk_item)
                
                # 提取风险等级
                risk_item['risk_level'] = self._extract_risk_level(risk_item)
                
                risk_items.append(risk_item)
        
        # 解析章节内容
        sections = self._parse_sections(content)
        for section in sections:
            risk_items.append(section)
        
        logger.info(f"解析完成，共提取 {len(risk_items)} 个风险项目")
        return risk_items
    
    def _classify_risk(self, risk_item: Dict[str, Any]) -> str:
        """对风险项目进行分类"""
        text = ' '.join([str(v) for v in risk_item.values() if isinstance(v, str)])
        text = text.lower()
        
        for category, config in RISK_CATEGORIES.items():
            for keyword in config['keywords']:
                if keyword in text:
                    return category
        
        return '其他风险'
    
    def _extract_risk_level(self, risk_item: Dict[str, Any]) -> Dict[str, Any]:
        """提取风险等级信息"""
        risk_level = {'probability': None, 'severity': None, 'level': None}
        
        # 查找综合评价字段
        for key, value in risk_item.items():
            if '评价' in key or '等级' in key:
                # 解析风险等级，如 "IV(Dd)" 或 "Ⅲ(EB)"
                match = re.search(r'[IVⅠ-Ⅴ]+\s*\(([a-eA-E])([a-eA-E])\)', str(value))
                if match:
                    severity = match.group(1).upper()
                    probability = match.group(2).lower()
                    risk_level['severity'] = severity
                    risk_level['probability'] = probability
                    risk_level['level'] = self._calculate_risk_level(probability, severity)
                    break
        
        return risk_level
    
    def _calculate_risk_level(self, probability: str, severity: str) -> str:
        """计算风险等级"""
        prob_values = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
        sev_values = {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5}
        
        prob_val = prob_values.get(probability, 3)
        sev_val = sev_values.get(severity, 3)
        
        risk_score = prob_val * sev_val
        
        if risk_score <= 6:
            return 'low'
        elif risk_score <= 12:
            return 'medium'
        elif risk_score <= 18:
            return 'high'
        else:
            return 'critical'
    
    def _parse_sections(self, content: str) -> List[Dict[str, Any]]:
        """解析章节内容"""
        sections = []
        
        # 按章节分割
        chapter_pattern = r'^#\s+(.+)$'
        section_pattern = r'^##\s+(.+)$'
        subsection_pattern = r'^###\s+(.+)$'
        
        lines = content.split('\n')
        current_chapter = None
        current_section = None
        current_content = []
        
        for line in lines:
            chapter_match = re.match(chapter_pattern, line)
            section_match = re.match(section_pattern, line)
            subsection_match = re.match(subsection_pattern, line)
            
            if chapter_match:
                if current_content:
                    sections.append(self._create_section_item(
                        current_chapter, current_section, '\n'.join(current_content)
                    ))
                current_chapter = chapter_match.group(1)
                current_section = None
                current_content = []
            elif section_match:
                if current_content:
                    sections.append(self._create_section_item(
                        current_chapter, current_section, '\n'.join(current_content)
                    ))
                current_section = section_match.group(1)
                current_content = []
            elif subsection_match:
                current_content.append(line)
            else:
                current_content.append(line)
        
        # 处理最后一个章节
        if current_content:
            sections.append(self._create_section_item(
                current_chapter, current_section, '\n'.join(current_content)
            ))
        
        return sections
    
    def _create_section_item(self, chapter: str, section: str, content: str) -> Dict[str, Any]:
        """创建章节项目"""
        return {
            'type': 'section',
            'chapter': chapter or '',
            'section': section or '',
            'content': content.strip(),
            'category': self._classify_risk({'content': content}),
            'source': 'Risk.md',
            'risk_level': {'probability': None, 'severity': None, 'level': 'medium'}
        }
    
    def create_embeddings(self, risk_items: List[Dict[str, Any]]) -> np.ndarray:
        """为风险项目创建向量嵌入"""
        logger.info("开始创建向量嵌入")
        
        if not self.embedding_model:
            self.load_embedding_model()
        
        texts = []
        for item in risk_items:
            # 组合文本内容
            text_parts = []
            
            if item.get('type') == 'section':
                text_parts.append(f"章节: {item.get('chapter', '')}")
                text_parts.append(f"小节: {item.get('section', '')}")
                text_parts.append(item.get('content', ''))
            else:
                # 表格数据
                for key, value in item.items():
                    if key not in ['table_index', 'row_index', 'source', 'category', 'risk_level']:
                        text_parts.append(f"{key}: {value}")
            
            text = ' '.join(text_parts)
            texts.append(text)
        
        # 创建嵌入
        embeddings = self.embedding_model.encode(
            texts,
            normalize_embeddings=EMBEDDING_CONFIG['normalize_embeddings'],
            show_progress_bar=True
        )
        
        logger.info(f"向量嵌入创建完成，形状: {embeddings.shape}")
        return embeddings

    def build_vector_index(self, embeddings: np.ndarray, risk_items: List[Dict[str, Any]]):
        """构建向量索引"""
        logger.info("开始构建向量索引")

        # 创建FAISS索引
        dimension = embeddings.shape[1]
        if VECTOR_DB_CONFIG['similarity_metric'] == 'cosine':
            # 使用内积索引，因为向量已经归一化
            index = faiss.IndexFlatIP(dimension)
        else:
            # 使用L2距离索引
            index = faiss.IndexFlatL2(dimension)

        # 添加向量到索引
        index.add(embeddings.astype('float32'))

        self.vector_index = index
        self.processed_data = risk_items
        self.metadata = [
            {
                'id': i,
                'category': item.get('category', ''),
                'risk_level': item.get('risk_level', {}),
                'source': item.get('source', ''),
                'type': item.get('type', 'table')
            }
            for i, item in enumerate(risk_items)
        ]

        logger.info(f"向量索引构建完成，包含 {index.ntotal} 个向量")
        return True

    def save_processed_data(self):
        """保存处理后的数据"""
        logger.info("保存处理后的数据")

        # 确保目录存在
        os.makedirs(VECTOR_DB_CONFIG['index_path'], exist_ok=True)

        # 保存FAISS索引
        index_file = os.path.join(VECTOR_DB_CONFIG['index_path'], 'risk_index.faiss')
        faiss.write_index(self.vector_index, index_file)

        # 保存处理后的数据
        data_file = os.path.join(VECTOR_DB_CONFIG['index_path'], 'risk_data.pkl')
        with open(data_file, 'wb') as f:
            pickle.dump(self.processed_data, f)

        # 保存元数据
        metadata_file = os.path.join(VECTOR_DB_CONFIG['index_path'], 'metadata.pkl')
        with open(metadata_file, 'wb') as f:
            pickle.dump(self.metadata, f)

        # 保存为JSON格式便于查看
        json_file = os.path.join(VECTOR_DB_CONFIG['index_path'], 'risk_data.json')
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(self.processed_data, f, ensure_ascii=False, indent=2)

        logger.info("数据保存完成")
        return True

    def load_processed_data(self):
        """加载已处理的数据"""
        logger.info("加载已处理的数据")

        try:
            # 加载FAISS索引
            index_file = os.path.join(VECTOR_DB_CONFIG['index_path'], 'risk_index.faiss')
            self.vector_index = faiss.read_index(index_file)

            # 加载处理后的数据
            data_file = os.path.join(VECTOR_DB_CONFIG['index_path'], 'risk_data.pkl')
            with open(data_file, 'rb') as f:
                self.processed_data = pickle.load(f)

            # 加载元数据
            metadata_file = os.path.join(VECTOR_DB_CONFIG['index_path'], 'metadata.pkl')
            with open(metadata_file, 'rb') as f:
                self.metadata = pickle.load(f)

            logger.info(f"数据加载完成，包含 {len(self.processed_data)} 个风险项目")
            return True

        except Exception as e:
            logger.warning(f"加载已处理数据失败: {e}")
            return False

    def search_similar_risks(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """搜索相似的风险项目"""
        if not self.embedding_model:
            self.load_embedding_model()

        if not self.vector_index:
            logger.error("向量索引未构建")
            return []

        # 为查询创建嵌入
        query_embedding = self.embedding_model.encode(
            [query],
            normalize_embeddings=EMBEDDING_CONFIG['normalize_embeddings']
        )

        # 搜索相似向量
        scores, indices = self.vector_index.search(
            query_embedding.astype('float32'), top_k
        )

        results = []
        for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
            if idx < len(self.processed_data):
                result = self.processed_data[idx].copy()
                result['similarity_score'] = float(score)
                result['rank'] = i + 1
                results.append(result)

        return results

    def get_statistics(self) -> Dict[str, Any]:
        """获取数据统计信息"""
        if not self.processed_data:
            return {}

        stats = {
            'total_risks': len(self.processed_data),
            'categories': {},
            'risk_levels': {},
            'sources': {}
        }

        for item in self.processed_data:
            # 分类统计
            category = item.get('category', '未分类')
            stats['categories'][category] = stats['categories'].get(category, 0) + 1

            # 风险等级统计
            risk_level = item.get('risk_level', {}).get('level', '未知')
            stats['risk_levels'][risk_level] = stats['risk_levels'].get(risk_level, 0) + 1

            # 来源统计
            source = item.get('source', '未知')
            stats['sources'][source] = stats['sources'].get(source, 0) + 1

        return stats

    def process_all(self, force_rebuild: bool = False) -> bool:
        """处理所有数据"""
        try:
            # 检查是否已有处理后的数据
            if not force_rebuild and self.load_processed_data():
                logger.info("使用已有的处理后数据")
                return True

            # 解析风险数据
            risk_file = FILE_PATHS['risk_knowledge_base']
            if not os.path.exists(risk_file):
                logger.error(f"风险知识库文件不存在: {risk_file}")
                return False

            risk_items = self.parse_risk_markdown(risk_file)

            # 创建向量嵌入
            embeddings = self.create_embeddings(risk_items)

            # 构建向量索引
            self.build_vector_index(embeddings, risk_items)

            # 保存处理后的数据
            self.save_processed_data()

            logger.info("数据预处理完成")
            return True

        except Exception as e:
            logger.error(f"数据预处理失败: {e}")
            return False

def main():
    """主函数"""
    from config import create_directories

    # 创建目录
    create_directories()

    # 初始化预处理器
    preprocessor = RiskDataPreprocessor()

    # 处理数据
    success = preprocessor.process_all(force_rebuild=True)

    if success:
        # 显示统计信息
        stats = preprocessor.get_statistics()
        print("\n=== 数据统计信息 ===")
        print(f"总风险项目数: {stats['total_risks']}")
        print(f"风险分类: {stats['categories']}")
        print(f"风险等级: {stats['risk_levels']}")
        print(f"数据来源: {stats['sources']}")

        # 测试搜索功能
        print("\n=== 搜索测试 ===")
        query = "发动机故障"
        results = preprocessor.search_similar_risks(query, top_k=3)
        print(f"查询: {query}")
        for i, result in enumerate(results, 1):
            print(f"{i}. 相似度: {result['similarity_score']:.3f}")
            print(f"   分类: {result.get('category', '未知')}")
            if result.get('风险项目'):
                print(f"   风险项目: {result['风险项目']}")
            print()

    else:
        print("数据预处理失败")

if __name__ == "__main__":
    main()
