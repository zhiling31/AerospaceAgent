# 航天质量风险管理智能体系统

## 系统概述

本系统是一个专业的航天质量风险管理智能体，基于LangChain和LangGraph框架构建，集成了先进的AI技术和风险管理方法论，为航天项目提供全面的风险识别、评估、应对和管理解决方案。

## 核心功能模块

### 1. 数据预处理模块 (`data_preprocessing.py`)
- **功能**: 智能解析Risk.md文件，构建向量数据库
- **技术**: HuggingFaceEmbeddings + FAISS向量检索
- **特性**: 
  - 自动风险分类和等级提取
  - 向量化存储结构化风险知识
  - 高效相似度检索

### 2. 风险识别引擎 (`risk_identification.py`)
- **功能**: FMEA、FTA分析，关键组件识别
- **技术**: 基于RAG的历史案例匹配
- **特性**:
  - 失效模式与影响分析(FMEA)
  - 故障树分析(FTA)
  - 风险优先数(RPN)计算

### 3. 风险评估系统 (`risk_assessment.py`)
- **功能**: 概率风险评价(PRA)和贝叶斯网络建模
- **技术**: 5×5风险矩阵 + 蒙特卡洛模拟
- **特性**:
  - 多维度风险量化评估
  - 贝叶斯推理调整
  - 置信度评估

### 4. 风险应对推荐系统 (`risk_response.py`)
- **功能**: 基于RAG的智能应对措施推荐
- **技术**: 向量相似度检索 + 策略模板匹配
- **特性**:
  - 四种应对策略(规避/缓解/转移/接受)
  - 成本效益分析
  - 实施计划生成

### 5. 风险分类报告生成 (`report_generator.py`)
- **功能**: 自动生成结构化风险清单和报告
- **技术**: 多格式输出(HTML/JSON/Excel)
- **特性**:
  - 五大风险类别分类
  - 可视化图表生成
  - 导出功能

### 6. 交互界面 (`app.py`)
- **功能**: Streamlit Web界面
- **技术**: 响应式设计 + 实时交互
- **特性**:
  - 自然语言查询
  - 可视化展示
  - 多功能集成

## 风险分类体系

系统支持以下五大风险类别：

1. **火箭总体技术风险**: 总体设计、系统集成相关风险
2. **箭体结构风险**: 结构强度、材料、制造工艺风险
3. **控制系统风险**: 导航、制导、控制系统风险
4. **典型单机产品风险**: 发动机、阀门、传感器等单机风险
5. **元器件风险**: 电子元器件、机械元件可靠性风险

## 技术架构

```
航天质量风险管理智能体
├── 数据层
│   ├── Risk.md文件解析
│   ├── 向量数据库(FAISS)
│   └── 结构化数据存储
├── 算法层
│   ├── 向量嵌入(HuggingFace)
│   ├── 相似度检索(RAG)
│   ├── 风险评估算法(PRA/Bayes)
│   └── 推荐算法
├── 业务层
│   ├── 风险识别引擎
│   ├── 风险评估系统
│   ├── 应对推荐系统
│   └── 报告生成器
└── 应用层
    ├── Web交互界面
    ├── API接口
    └── 命令行工具
```

## 安装和配置

### 1. 环境要求
- Python 3.8+
- 8GB+ RAM (推荐)
- 2GB+ 磁盘空间

### 2. 安装依赖
```bash
cd demo_risk
pip install -r requirements.txt
```

### 3. 配置文件
编辑 `config.py` 文件，配置以下参数：
- LLM API密钥和模型配置
- 向量数据库设置
- 文件路径配置

### 4. 准备数据
确保根目录下存在 `Risk.md` 文件，包含风险数据。

## 使用方法

### 1. 命令行模式

#### 演示模式（推荐首次使用）
```bash
python main.py --mode demo
```

#### Web界面模式
```bash
python main.py --mode web
# 或直接运行
streamlit run app.py
```

#### 交互查询模式
```bash
python main.py --mode query
```

#### 仅初始化系统
```bash
python main.py --init-only
```

### 2. Web界面使用

启动Web界面后，在浏览器访问 `http://localhost:8501`

**主要功能页面：**
- **系统概览**: 查看风险统计和分布
- **风险查询**: 自然语言智能搜索
- **风险识别**: FMEA/FTA分析工具
- **风险评估**: 多维度风险量化评估
- **风险应对**: 智能推荐应对措施
- **报告生成**: 自动生成多格式报告
- **可视化分析**: 交互式图表分析

### 3. API调用示例

```python
from data_preprocessing import RiskDataPreprocessor
from risk_assessment import RiskAssessmentEngine

# 初始化
preprocessor = RiskDataPreprocessor()
assessment_engine = RiskAssessmentEngine()

# 风险搜索
results = preprocessor.search_similar_risks("发动机故障", top_k=5)

# 风险评估
result = assessment_engine.assess_component_risk("控制系统")
print(f"风险等级: {result.risk_level.value}")
```

## 输出文件说明

系统运行后会在以下目录生成文件：

```
demo_risk/
├── output/
│   ├── reports/           # 生成的报告文件
│   │   ├── risk_report.html
│   │   ├── risk_report.json
│   │   └── risk_report.xlsx
│   ├── visualizations/    # 可视化图表
│   │   └── risk_visualization.html
│   └── exports/          # 导出文件
├── vector_db/            # 向量数据库文件
└── risk_management.log   # 系统日志
```

## 核心算法说明

### 1. 风险矩阵评估
采用5×5风险矩阵，概率等级(a-e)×严重度等级(A-E)：
- 绿色区域(1-6): 低风险，可接受
- 黄色区域(8-12): 中等风险，需关注
- 橙色区域(15-16): 高风险，需措施
- 红色区域(20-25): 极高风险，立即处理

### 2. 向量检索算法
使用sentence-transformers/all-MiniLM-L6-v2模型：
- 文本向量化维度: 384
- 相似度计算: 余弦相似度
- 检索方式: FAISS近似最近邻

### 3. 风险评估算法
综合考虑多个因素：
- 历史案例相似度权重
- 贝叶斯网络调整
- 环境因素影响
- 置信度评估

## 扩展开发

### 1. 添加新的风险类别
在 `config.py` 中的 `RISK_CATEGORIES` 添加新类别定义。

### 2. 自定义评估算法
继承 `RiskAssessmentEngine` 类，重写评估方法。

### 3. 集成外部数据源
修改 `data_preprocessing.py`，添加新的数据解析器。

### 4. 自定义报告模板
修改 `report_generator.py` 中的模板定义。

## 故障排除

### 常见问题

1. **初始化失败**
   - 检查Risk.md文件是否存在
   - 确认依赖包已正确安装
   - 查看日志文件获取详细错误信息

2. **向量检索无结果**
   - 检查查询关键词是否合适
   - 确认向量数据库已正确构建
   - 尝试使用不同的查询词

3. **Web界面无法访问**
   - 确认端口8501未被占用
   - 检查防火墙设置
   - 尝试使用不同端口

4. **报告生成失败**
   - 检查输出目录权限
   - 确认磁盘空间充足
   - 查看错误日志

### 日志分析
系统日志保存在 `risk_management.log`，包含详细的运行信息和错误信息。

## 性能优化建议

1. **大数据集处理**: 考虑使用分批处理和增量更新
2. **向量检索优化**: 调整FAISS索引参数
3. **内存使用**: 使用数据流处理减少内存占用
4. **并发处理**: 利用多线程处理批量任务

## 版本信息

- **当前版本**: v1.0.0
- **开发框架**: LangChain + LangGraph
- **AI模型**: Qwen-max-latest
- **向量模型**: sentence-transformers/all-MiniLM-L6-v2
- **Web框架**: Streamlit

## 技术支持

如遇到技术问题，请：
1. 查看系统日志文件
2. 检查配置文件设置
3. 参考本文档的故障排除部分
4. 提供详细的错误信息和运行环境

---

**注意**: 本系统为航天质量风险管理专用工具，请确保在安全的环境中使用，并遵守相关的数据安全规定。
