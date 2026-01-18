# 项目结构说明

## 后端项目结构

```
pm-agent/
├── agent.py              # 核心 Agent 逻辑，实现 ToB/ToC 模式分析
├── app.py                # FastAPI 服务器，提供 RESTful API
├── models.py             # Pydantic 数据模型定义
├── data_processor.py     # 多格式数据处理（JSON/Excel/Word/PDF）
├── pdf_generator.py      # PDF 报告生成器
├── example_usage.py     # 使用示例代码
├── requirements.txt      # Python 依赖列表
├── start_server.sh       # 服务器启动脚本
├── .env.example          # 环境变量配置示例
├── .gitignore           # Git 忽略文件
├── LICENSE              # MIT 许可证
├── README.md            # 项目说明文档
├── API_README.md        # API 详细文档
├── QUICK_START.md       # 快速开始指南
├── FRONTEND_INTEGRATION.md  # 前后端对接指南
└── PROJECT_STRUCTURE.md # 本文件
```

## 前端项目结构

```
frontend/
├── src/
│   ├── lib/
│   │   ├── api.ts       # API 服务封装
│   │   └── utils.ts     # 工具函数
│   ├── components/
│   │   └── dashboard/    # 仪表板组件
│   │       ├── Sidebar.tsx
│   │       ├── ActionBar.tsx
│   │       ├── ThinkingChain.tsx
│   │       ├── PainPointMatrix.tsx
│   │       └── PRDPreview.tsx
│   ├── pages/
│   │   ├── Index.tsx    # 主页面
│   │   └── NotFound.tsx
│   ├── data/
│   │   └── mockData.ts  # 模拟数据
│   └── hooks/           # React Hooks
├── public/              # 静态资源
├── .env.example         # 环境变量示例
├── package.json         # 依赖配置
└── vite.config.ts       # Vite 配置
```

## 代码规范

### Python 代码规范

- 遵循 PEP 8 代码风格
- 使用类型提示（Type Hints）
- 函数和类都有完整的文档字符串
- 使用 Pydantic 进行数据验证

### TypeScript 代码规范

- 使用 TypeScript 严格模式
- 所有 API 调用都有类型定义
- 使用 ESLint 进行代码检查
- 组件使用函数式组件和 Hooks

## 文件说明

### 核心文件

- `agent.py`: 实现 AI Agent 的核心逻辑，包括痛点分析和 PRD 生成
- `app.py`: FastAPI 服务器，提供 HTTP API 接口
- `models.py`: 定义所有数据模型，确保类型安全
- `data_processor.py`: 处理多种格式的输入文件
- `pdf_generator.py`: 生成精美的 PDF 报告

### 配置文件

- `requirements.txt`: Python 依赖
- `package.json`: Node.js 依赖（前端）
- `.env.example`: 环境变量示例
- `.gitignore`: Git 忽略规则

### 文档文件

- `README.md`: 项目主文档
- `API_README.md`: API 详细文档
- `QUICK_START.md`: 快速开始指南
- `FRONTEND_INTEGRATION.md`: 前后端对接指南

## 依赖管理

### 后端依赖

主要依赖：
- `fastapi`: Web 框架
- `uvicorn`: ASGI 服务器
- `langchain`: LLM 框架
- `langchain-openai`: OpenAI 兼容接口
- `pydantic`: 数据验证
- `weasyprint`: PDF 生成
- `pandas`: 数据处理
- `openpyxl`: Excel 支持
- `python-docx`: Word 支持
- `PyPDF2`: PDF 读取

### 前端依赖

主要依赖：
- `react`: UI 框架
- `typescript`: 类型系统
- `vite`: 构建工具
- `tailwindcss`: CSS 框架
- `shadcn/ui`: UI 组件库
- `react-query`: 数据获取
- `react-router-dom`: 路由

## 环境变量

### 后端环境变量

- `DEEPSEEK_API_KEY`: DeepSeek API 密钥（必需）
- `DEEPSEEK_API_BASE_URL`: API 基础 URL（可选）
- `DEEPSEEK_MODEL`: 模型名称（可选）
- `API_HOST`: 服务器主机（可选，默认 0.0.0.0）
- `API_PORT`: 服务器端口（可选，默认 8000）

### 前端环境变量

- `VITE_API_BASE_URL`: 后端 API 地址（必需）
- `VITE_DEEPSEEK_API_KEY`: DeepSeek API 密钥（可选，也可通过请求传递）

## 开发流程

1. **后端开发**
   - 修改代码后，服务器会自动重载（开发模式）
   - 使用 `./start_server.sh` 启动服务器
   - 访问 http://localhost:8000/docs 查看 API 文档

2. **前端开发**
   - 使用 `npm run dev` 启动开发服务器
   - 代码修改后自动热重载
   - 访问 http://localhost:8080 查看应用

3. **测试**
   - 后端：使用 `example_usage.py` 进行功能测试
   - 前端：在浏览器中测试完整流程
   - API：使用 http://localhost:8000/docs 进行 API 测试

## 部署建议

### 后端部署

- 使用 `uvicorn` 作为生产服务器
- 配置反向代理（Nginx）
- 使用环境变量管理敏感信息
- 配置日志记录

### 前端部署

- 使用 `npm run build` 构建生产版本
- 部署到静态文件服务器
- 配置环境变量
- 使用 HTTPS

