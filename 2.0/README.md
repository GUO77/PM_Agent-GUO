# DeepSeek PM Agent 2.0

基于 DeepSeek AI 的智能产品经理 Agent，支持 ToB/ToC 模式切换，自动分析用户反馈并生成 PRD 文档。

## 📌 版本说明

这是 **PM Agent 2.0 迭代版本**，相比 1.0 版本的主要改进：

### 2.0 版本新特性
- ✨ **层级视图与拖拽排序**：支持痛点卡片拖拽排序，功能需求按分数排序
- ✨ **树形勾选联动**：痛点与功能需求的父子节点勾选联动
- ✨ **所见即所得导出**：JSON/PDF/Markdown 导出支持用户自定义排序和筛选
- ✨ **全局参数校准**：支持用户规模、开发资源、战略重点等参数配置
- ✨ **验收标准优化**：强制生成成功和异常场景的验收标准
- ✨ **性能优化**：功能需求评分并行化，大幅提升生成速度
- ✨ **前端完整集成**：包含完整的前端代码，支持前后端一体化运行

### 与 1.0 版本的差异
- **目录结构**：核心代码移至 `agent/` 目录，符合比赛要求
- **启动方式**：使用 `main.py` 作为启动入口
- **前端集成**：包含完整的前端代码在 `frontend/` 目录
- **环境配置**：提供 `.env.example` 模板文件

## ✨ 特性

- 🤖 **AI 驱动的痛点分析**：使用 DeepSeek AI 进行深度用户反馈分析
- 📊 **ToB/ToC 双模式**：针对不同产品类型提供专业分析视角
- 📝 **自动生成 PRD**：基于分析结果自动生成完整的产品需求文档
- 📄 **多格式支持**：支持 JSON、Excel、Word、PDF 等多种输入格式
- 🎨 **精美 PDF 报告**：使用 WeasyPrint 生成专业的 PDF 文档
- 🌐 **RESTful API**：提供完整的 API 接口供前端调用
- 🔄 **前后端分离**：支持独立部署和扩展
- 🎯 **ICE/RICE 优先级评估**：支持两种优先级评估模型

## 🚀 快速开始

### 环境要求

- Python 3.9+
- Node.js 16+ (用于前端)
- npm 或 yarn

### 后端安装与启动

```bash
# 1. 进入2.0目录
cd 2.0

# 2. 安装Python依赖
pip install -r requirements.txt

# 3. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入你的 DeepSeek API Key
# 获取API密钥：https://www.deepseek.com/ 或胜算云平台

# 4. 启动服务器
python3 main.py
# 或
python3 -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

服务器启动后，访问：
- API 文档：http://localhost:8000/docs
- 健康检查：http://localhost:8000/health

### 前端安装与启动

```bash
# 1. 进入前端目录
cd 2.0/frontend

# 2. 安装依赖
npm install

# 3. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，配置后端API地址（默认：http://localhost:8000）

# 4. 启动开发服务器
npm run dev
```

前端启动后，访问：http://localhost:8080（或终端显示的地址）

## 📁 项目结构

```
2.0/
├── agent/                    # 核心逻辑代码目录
│   ├── __init__.py
│   ├── agent.py             # 核心Agent逻辑
│   ├── models.py            # 数据模型定义
│   ├── utils.py             # 工具函数
│   ├── data_processor.py    # 多格式数据处理
│   ├── data_extractor.py    # 数据提取
│   ├── pdf_generator.py     # PDF生成器
│   └── utils/               # 工具子目录
│       └── acceptance_validator.py
├── frontend/                 # 前端代码目录
│   ├── src/                 # 源代码
│   ├── public/              # 静态资源
│   ├── package.json         # 前端依赖
│   └── .env.example         # 前端环境变量示例
├── main.py                   # 启动入口文件
├── app.py                    # FastAPI应用
├── requirements.txt          # Python依赖包清单
├── .env.example              # 后端环境变量示例
├── .gitignore                # Git忽略文件
├── LICENSE                   # MIT开源协议
└── README.md                 # 本文件
```

## 🔧 配置

### 后端环境变量（`.env`）

```env
# DeepSeek API 配置
DEEPSEEK_API_KEY=your-api-key-here
DEEPSEEK_API_BASE_URL=https://router.shengsuanyun.com/api/v1
DEEPSEEK_MODEL=deepseek/deepseek-v3.2-think

# 服务器配置
API_HOST=0.0.0.0
API_PORT=8000
```

### 前端环境变量（`frontend/.env`）

```env
# API配置
VITE_API_BASE_URL=http://localhost:8000
VITE_DEEPSEEK_API_KEY=
```

## 📡 API 文档

启动服务器后，访问 http://localhost:8000/docs 查看完整的 API 文档。

主要端点：
- `GET /health` - 健康检查
- `POST /api/process` - 处理反馈数据
- `POST /api/upload` - 上传文件并处理
- `POST /api/generate-pdf` - 生成 PDF 报告

## 💡 使用示例

### 通过前端界面使用

1. 启动后端和前端服务
2. 在浏览器中打开前端地址（如 http://localhost:8080）
3. 上传反馈文件或输入反馈内容
4. 选择模型、模式和分析模型
5. 点击发送，等待分析完成
6. 查看生成的PRD，支持导出JSON/PDF/Markdown

### API 调用示例

```bash
curl -X POST "http://localhost:8000/api/upload" \
  -F "file=@sample_input.json" \
  -F "product_name=我的产品" \
  -F "product_description=产品描述" \
  -F "product_mode=ToC" \
  -F "priority_model=ICE"
```

## 📋 依赖要求

### 系统依赖（PDF生成需要）

- **macOS**: `brew install cairo pango gdk-pixbuf libffi`
- **Ubuntu**: `sudo apt-get install libcairo2 libpango-1.0-0 libgdk-pixbuf2.0-0`
- **Windows**: 推荐使用 xhtml2pdf 作为替代

### Python 依赖

见 `requirements.txt`

### 前端依赖

见 `frontend/package.json`

## 🔍 复现性说明

本版本已确保在全新环境中可以正常运行：

- ✅ 无硬编码路径：所有路径使用相对路径
- ✅ 环境变量模板：提供 `.env.example` 和 `frontend/.env.example`
- ✅ 依赖清单完整：`requirements.txt` 和 `package.json` 包含所有依赖
- ✅ 启动入口明确：`main.py` 作为启动入口

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🙏 致谢

- [DeepSeek](https://www.deepseek.com/) - AI 模型支持
- [LangChain](https://www.langchain.com/) - LLM 框架
- [FastAPI](https://fastapi.tiangolo.com/) - Web 框架
- [WeasyPrint](https://weasyprint.org/) - PDF 生成
- [React](https://react.dev/) - 前端框架
- [Vite](https://vitejs.dev/) - 前端构建工具
