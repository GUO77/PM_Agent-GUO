# DeepSeek PM Agent

基于 DeepSeek AI 的智能产品经理 Agent，支持 ToB/ToC 模式切换，自动分析用户反馈并生成 PRD 文档。

## 📁 项目结构

```
pm-agent/
├── agent/              # 核心逻辑代码
│   ├── __init__.py
│   ├── agent.py        # 核心Agent逻辑
│   ├── models.py       # 数据模型
│   ├── utils.py        # 工具函数
│   ├── data_processor.py
│   ├── data_extractor.py
│   └── pdf_generator.py
├── main.py             # 启动入口文件
├── app.py              # FastAPI应用
├── requirements.txt    # 依赖包清单
└── LICENSE             # MIT开源协议
```

## ✨ 特性

- 🤖 **AI 驱动的痛点分析**：使用 DeepSeek AI 进行深度用户反馈分析
- 📊 **ToB/ToC 双模式**：针对不同产品类型提供专业分析视角
- 📝 **自动生成 PRD**：基于分析结果自动生成完整的产品需求文档
- 📄 **多格式支持**：支持 JSON、Excel、Word、PDF 等多种输入格式
- 🎨 **精美 PDF 报告**：使用 WeasyPrint 生成专业的 PDF 文档
- 🌐 **RESTful API**：提供完整的 API 接口供前端调用

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件（或设置环境变量）：

```bash
DEEPSEEK_API_KEY=your-api-key-here
DEEPSEEK_API_BASE_URL=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-chat
```

### 3. 启动服务器

```bash
# 方式1：使用 main.py（推荐）
python3 main.py

# 方式2：使用 uvicorn
python3 -m uvicorn app:app --host 0.0.0.0 --port 8000
```

服务器启动后，访问：
- API 文档：http://localhost:8000/docs
- 健康检查：http://localhost:8000/health

## 📖 API 使用

### 处理反馈数据

```bash
POST /api/process
Content-Type: application/json

{
  "product_name": "产品名称",
  "product_description": "产品描述",
  "product_mode": "ToC",
  "feedback_data": [
    {
      "id": "F001",
      "source": "用户反馈",
      "user_level": "VIP用户",
      "content": "反馈内容"
    }
  ],
  "api_key": "your-api-key",
  "priority_model": "ICE"
}
```

### 上传文件处理

```bash
POST /api/upload
Content-Type: multipart/form-data

file: <文件>
product_name: "产品名称"
api_key: "your-api-key"
priority_model: "ICE"
```

### 生成PDF报告

```bash
POST /api/generate-pdf
Content-Type: application/json

{
  "product_mode": "ToC",
  "analysis_summary": [...],
  "generated_prd": {...}
}
```

## 🔧 开发

### 项目结构说明

- `/agent`：核心逻辑代码，包含所有业务逻辑
- `/main.py`：程序入口文件，启动 FastAPI 服务器
- `/app.py`：FastAPI 应用定义和路由
- `/requirements.txt`：Python 依赖包清单

### 环境要求

- Python 3.9+
- 所有依赖见 `requirements.txt`

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
