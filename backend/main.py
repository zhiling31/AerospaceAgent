from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import sys
import os
import json
import logging

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_preprocessing import RiskDataPreprocessor
from risk_identification import RiskIdentificationEngine
from risk_assessment import RiskAssessmentEngine
from risk_response import RiskResponseEngine
from report_generator import RiskReportGenerator

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="航天风险管理系统API",
    description="专业的航天质量风险管理平台后端API",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件 - 支持根目录下的图片文件
import os
static_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# 全局变量存储引擎实例
engines = {
    'preprocessor': None,
    'identification': None,
    'assessment': None,
    'response': None,
    'report_generator': None
}

# 数据模型
class RiskItem(BaseModel):
    title: str
    content: str
    category: str
    risk_level: Optional[str] = None

class AssessmentParams(BaseModel):
    risk_item: Dict[str, Any]
    method: str = "定量风险评估"
    depth: str = "基础分析"
    include_uncertainty: bool = True
    include_sensitivity: bool = False

@app.on_event("startup")
async def startup_event():
    """应用启动时初始化所有引擎"""
    logger.info("正在初始化风险管理系统...")
    
    try:
        # 初始化数据预处理器
        engines['preprocessor'] = RiskDataPreprocessor()
        if not engines['preprocessor'].initialize():
            logger.error("数据预处理器初始化失败")
            return
        
        # 初始化风险识别引擎
        engines['identification'] = RiskIdentificationEngine()
        if not engines['identification'].initialize():
            logger.error("风险识别引擎初始化失败")
            return
        
        # 初始化风险评估引擎
        engines['assessment'] = RiskAssessmentEngine()
        if not engines['assessment'].initialize():
            logger.error("风险评估引擎初始化失败")
            return
        
        # 初始化风险应对引擎
        engines['response'] = RiskResponseEngine()
        if not engines['response'].initialize():
            logger.error("风险应对引擎初始化失败")
            return
        
        # 初始化报告生成器
        engines['report_generator'] = RiskReportGenerator()
        if not engines['report_generator'].initialize():
            logger.error("报告生成器初始化失败")
            return
        
        logger.info("风险管理系统初始化完成")
        
    except Exception as e:
        logger.error(f"系统初始化失败: {e}")

@app.get("/")
async def root():
    """根路径"""
    return {"message": "航天风险管理系统API", "status": "running"}

@app.get("/overview")
async def get_overview():
    """获取系统概览数据"""
    try:
        # mock
        return {
            "total_risks": 70,
            "high_risks": 15,
            "categories": 6,
            "assessments": 500,
            "risk_distribution": [
                { "value": 8, "name": "低风险" },
                { "value": 23, "name": "中风险" },
                { "value": 22, "name": "高风险" },
                { "value": 15, "name": "极高风险" }
            ],
            "category_names": ["推进系统", "控制系统", "结构系统", "电力系统", "热控系统", "其他"],
            "category_counts": [14, 13, 118, 98, 87, 128]
        }
        if not engines['preprocessor'] or not engines['preprocessor'].processed_data:
            raise HTTPException(status_code=500, detail="数据未加载")
        
        data = engines['preprocessor'].processed_data
        total_risks = len(data)
        
        # 统计高风险项目
        high_risk_count = 0
        categories = set()
        
        for item in data:
            category = item.get('category', '其他')
            categories.add(category)
            
            # 简单的高风险判断逻辑
            content = item.get('content', '').lower()
            if any(keyword in content for keyword in ['爆炸', '失效', '故障', '泄漏', '火灾']):
                high_risk_count += 1
        
        return {
            "total_risks": total_risks,
            "high_risks": high_risk_count,
            "categories": len(categories),
            "assessments": int(total_risks * 0.76),  # 假设76%已评估
            "status": "success"
        }
        
    except Exception as e:
        logger.error(f"获取概览数据失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/risks")
async def get_risks(category: Optional[str] = None, limit: int = 100):
    """获取风险项目列表"""
    try:
        if not engines['preprocessor'] or not engines['preprocessor'].processed_data:
            raise HTTPException(status_code=500, detail="数据未加载")
        
        data = engines['preprocessor'].processed_data
        
        # 过滤数据
        if category:
            data = [item for item in data if item.get('category') == category]
        
        # 限制返回数量
        data = data[:limit]
        
        return {
            "risks": data,
            "total": len(data),
            "status": "success"
        }
        
    except Exception as e:
        logger.error(f"获取风险列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))



@app.post("/identify")
async def identify_risks(uerInput: dict):
    """风险识别分析"""
    try:
        user_input = uerInput['text']
        if not engines['identification']:
            raise HTTPException(status_code=500, detail="风险识别引擎未初始化")
        
        # 根据用户输入选择分析方法
        user_input_lower = user_input.lower()
        
        if any(keyword in user_input_lower for keyword in ['失效', '故障模式', 'fmea']):
            result = engines['identification'].perform_fmea_analysis(user_input)
            analysis_type = "FMEA分析"
        elif any(keyword in user_input_lower for keyword in ['故障树', 'fta']):
            result = engines['identification'].build_fault_tree(user_input)
            analysis_type = "FTA分析"
        elif any(keyword in user_input_lower for keyword in ['关键组件', '重要组件']):
            result = engines['identification'].identify_critical_components(user_input)
            analysis_type = "关键组件识别"
        else:
            # 默认使用FMEA分析
            result = engines['identification'].perform_fmea_analysis(user_input)
            analysis_type = "FMEA分析"
        
        return {
            "analysis_type": analysis_type,
            "result": result,
            "user_input": user_input,
            "status": "success"
        }
        
    except Exception as e:
        logger.error(f"风险识别失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/assess")
async def assess_risk(params: AssessmentParams):
    """风险评估"""
    try:
        if not engines['assessment']:
            raise HTTPException(status_code=500, detail="风险评估引擎未初始化")
        
        result = engines['assessment'].assess_risk_with_mcp(params.dict())
        
        return {
            "assessment_result": result,
            "status": "success"
        }
        
    except Exception as e:
        logger.error(f"风险评估失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))



@app.post("/response")
async def get_risk_response(user_input: dict):
    """获取风险应对建议"""
    try:
        risk_description = user_input["text"]
        if not engines['response']:
            raise HTTPException(status_code=500, detail="风险应对引擎未初始化")
        # recommendations格式是list，如["建议1", "建议2"]
        recommendations = engines['response'].get_recommendations(risk_description)
        
        return {
            "recommendations": recommendations,
            "risk_description": risk_description,
            "status": "success"
        }
        
    except Exception as e:
        logger.error(f"获取风险应对建议失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """文件上传"""
    try:
        if not engines['preprocessor']:
            raise HTTPException(status_code=500, detail="数据预处理器未初始化")
        
        # 读取文件内容
        content = await file.read()
        content_str = content.decode('utf-8')
        
        # 解析文件内容（简化版）
        lines = content_str.split('\n')
        imported_data = []
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                imported_data.append({
                    'title': line[:50] + '...' if len(line) > 50 else line,
                    'content': line,
                    'category': '其他',
                    'source': file.filename
                })
        
        # 添加到现有数据
        if engines['preprocessor'].processed_data:
            engines['preprocessor'].processed_data.extend(imported_data)
        else:
            engines['preprocessor'].processed_data = imported_data
        
        # 保存数据
        engines['preprocessor'].save_processed_data()
        
        return {
            "imported_count": len(imported_data),
            "filename": file.filename,
            "status": "success"
        }
        
    except Exception as e:
        logger.error(f"文件上传失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))



@app.post("/reports")
async def generate_report(user_input: dict):
    """生成报告"""
    try:
        reportType = user_input["reportType"]
        startDate = user_input["startDate"]
        endDate = user_input["endDate"]
        # mock数据
        mock = {
            "title": "综合风险评估报告结果测试",
            "reportType": "综合风险",
            "dateRange": [startDate, endDate],
            "sections": [
                {
                "title": "风险概况",
                "content": [
                    "系统整体风险等级：中",
                    "共识别风险项：42个",
                    "高风险项：8个"
                ]
                },
                {
                "title": "关键风险项",
                "content": [
                    "推进系统燃料泄漏风险",
                    "控制系统信号干扰风险"
                ]
                }
            ]
        }
        return mock
        
    except Exception as e:
        logger.error(f"生成报告失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/visualization/stats")
async def get_visualization_stats():
    """获取可视化统计信息"""
    try:
        # mock
        return {
            "total": 7080,
            "highRisk": 1560,
            "categories": 60,
            "assessed": 5420,
            "status": "success"
        }
    except Exception as e:
        logger.error(f"获取统计信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/visualization/chart")
async def get_visualization_chart(data: dict):
    """获取图表数据"""
    try:
        chart_type = data.get("chartType", "pie")
        data_type = data.get("dataType", "risk_level")
        # mock
        if chart_type == "pie":
            return {
                "pieData": [
                    {"value": 890, "name": "低风险", "itemStyle": {"color": "#52c41a"}},
                    {"value": 2340, "name": "中风险", "itemStyle": {"color": "#faad14"}},
                    {"value": 2290, "name": "高风险", "itemStyle": {"color": "#ff4d4f"}},
                    {"value": 1560, "name": "极高风险", "itemStyle": {"color": "#8c8c8c"}}
                ],
                "status": "success"
            }
        elif chart_type == "bar":
            return {
                "barData": {
                    "xAxis": ["推进系统", "控制系统", "结构系统", "电力系统", "热控系统", "其他"],
                    "series": [1450, 1320, 118, 98, 87, 128]
                },
                "status": "success"
            }
        elif chart_type == "line":
            return {
                "lineData": {
                    "xAxis": ["1月", "2月", "3月", "4月", "5月", "6月"],
                    "series": [
                        {"name": "新增风险", "data": [120, 190, 15, 23, 18, 21]},
                        {"name": "已缓解风险", "data": [80, 140, 12, 18, 16, 19]}
                    ]
                },
                "status": "success"
            }
        else:
            return {
                "pieData": [],
                "status": "error",
                "message": "不支持的图表类型"
            }
            
    except Exception as e:
        logger.error(f"获取图表数据失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
