# 航天风险管理系统 - Vue & React 前端

## 系统架构

本系统现在支持三种前端框架：

1. **Streamlit** (原有) - `app.py`
2. **Vue.js 3** (新增) - `frontend/vue/`
3. **React 18** (新增) - `frontend/react/`
4. **FastAPI后端** (新增) - `backend/`

## 快速启动

### 1. 启动后端API服务
```bash
# 方法1：使用批处理文件
start_backend.bat

# 方法2：手动启动
cd backend
python main.py
```
后端将在 http://localhost:8000 启动

### 2. 启动Vue前端
```bash
# 方法1：使用批处理文件
start_vue.bat

# 方法2：手动启动
cd frontend/vue
npm install
npm run dev
```
Vue前端将在 http://localhost:3000 启动

## 功能特性

### Vue.js 前端特性
- 🎨 Element Plus UI组件库
- 📊 ECharts图表可视化
- 🚀 Vite构建工具
- 📱 响应式设计
- 🔄 Vue Router路由管理


### FastAPI 后端特性
- ⚡ 高性能异步API
- 📝 自动API文档生成
- 🔄 CORS跨域支持
- 📁 文件上传处理
- 🤖 集成原有AI引擎

## 系统功能模块

1. **系统概览** - 风险统计和关键指标展示
2. **风险识别** - 智能风险识别和分析
3. **风险评估** - MCP工具风险评估
4. **风险应对** - 风险应对建议生成
5. **文件导入** - 支持.md和.txt文件导入
6. **报告生成** - 多种格式风险报告
7. **可视化分析** - 交互式图表分析

## 技术栈

### 前端技术
- **Vue.js 3** + Composition API
- **Element Plus** / **Ant Design**
- **ECharts** 图表库
- **Axios** HTTP客户端
- **Vite** 构建工具

### 后端技术
- **FastAPI** Web框架
- **Uvicorn** ASGI服务器
- **Pydantic** 数据验证
- **原有AI引擎** 集成

## 已修复问题

✅ **UnboundLocalError修复**
- 移除了重复的`import os`语句
- 修复了文件导入功能中的变量作用域问题

✅ **Rocket.png图片显示**
- Streamlit版本：主界面右侧显示
- Vue版本：侧边栏和主页面显示
- React版本：侧边栏和主页面显示

✅ **Web框架替换**
- 完成Vue.js前端开发
- 完成React前端开发
- 创建FastAPI后端API

## 开发说明

### 项目结构
```
demo_risk/
├── app.py                 # Streamlit应用 (原有)
├── backend/               # FastAPI后端
│   └── main.py
├── frontend/
│   ├── vue/              # Vue.js前端
│   │   ├── src/
│   │   ├── package.json
│   │   └── vite.config.js
├── start_vue.bat         # Vue启动脚本
├── start_react.bat       # React启动脚本
└── start_backend.bat     # 后端启动脚本
```

### API接口
- `GET /overview` - 获取系统概览数据
- `GET /risks` - 获取风险项目列表
- `POST /identify` - 风险识别分析
- `POST /assess` - 风险评估
- `POST /response` - 风险应对建议
- `POST /upload` - 文件上传

## 注意事项

1. 确保Python环境已安装所需依赖
2. 确保Node.js环境支持Vue和React开发
3. 后端需要先启动，前端才能正常工作
4. Rocket.png图片需要放在根目录下
5. 三个前端可以同时运行，互不冲突

## 下一步计划

- [ ] 完善API接口功能
- [ ] 添加用户认证系统
- [ ] 优化图表交互体验
- [ ] 添加实时数据更新
- [ ] 完善错误处理机制
