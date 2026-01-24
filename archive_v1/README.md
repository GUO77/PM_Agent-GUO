# DeepSeek PM Agent

基于 DeepSeek AI 的智能产品经理 Agent，支持 ToB/ToC 模式切换，自动分析用户反馈并生成 PRD 文档。

## ✨ 特性

- 🤖 **AI 驱动的痛点分析**：使用 DeepSeek AI 进行深度用户反馈分析
- 📊 **ToB/ToC 双模式**：针对不同产品类型提供专业分析视角
- 📝 **自动生成 PRD**：基于分析结果自动生成完整的产品需求文档
- 📄 **多格式支持**：支持 JSON、Excel、Word、PDF 等多种输入格式
- 🎨 **精美 PDF 报告**：使用 WeasyPrint 生成专业的 PDF 文档
- 🌐 **RESTful API**：提供完整的 API 接口供前端调用
- 🔄 **前后端分离**：支持独立部署和扩展

## 🚀 快速开始

### 后端安装

```bash
# 克隆项目
git clone <repository-url>
cd pm-agent

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入你的 DeepSeek API Key

# 启动服务器
./start_server.sh
# 或
python3 app.py
```

### 前端安装

```bash
cd frontend  # 或你的前端项目目录

# 安装依赖
npm install

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，配置 API 地址

# 启动开发服务器
npm run dev
```

## 📁 项目结构

```
pm-agent/
├── agent.py              # 核心 Agent 逻辑
├── app.py                # FastAPI 服务器
├── models.py             # 数据模型定义
├── data_processor.py     # 多格式数据处理
├── pdf_generator.py      # PDF 生成器
├── example_usage.py      # 使用示例
├── requirements.txt      # Python 依赖
├── start_server.sh      # 启动脚本
└── README.md            # 本文件
```

## 🔧 配置

### 环境变量

后端环境变量（`.env`）：
```env
DEEPSEEK_API_KEY=your-api-key
DEEPSEEK_API_BASE_URL=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-chat
API_HOST=0.0.0.0
API_PORT=8000
```

前端环境变量（`.env`）：
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_DEEPSEEK_API_KEY=your-api-key
```

## 📡 API 文档

启动服务器后，访问 http://localhost:8000/docs 查看完整的 API 文档。

主要端点：
- `GET /health` - 健康检查
- `POST /api/process` - 处理反馈数据
- `POST /api/upload` - 上传文件并处理
- `POST /api/generate-pdf` - 生成 PDF 报告

## 💡 使用示例

### Python 代码示例

```python
from agent import PMAgent
from models import InputData, ProductInfo, FeedbackItem

# 初始化 Agent
agent = PMAgent(api_key="your-api-key")

# 准备数据
input_data = InputData(
    product_info=ProductInfo(
        name="我的产品",
        description="产品描述",
        mode="ToC"
    ),
    feedback_data=[
        FeedbackItem(
            id="F001",
            source="AppStore",
            user_level="VIP",
            content="反馈内容"
        )
    ]
)

# 处理数据
result = agent.process(input_data)

# 查看结果
print(result.analysis_summary)
print(result.generated_prd)
```

### API 调用示例

```bash
curl -X POST "http://localhost:8000/api/process" \
  -H "Content-Type: application/json" \
  -d '{
    "product_name": "我的产品",
    "product_description": "产品描述",
    "product_mode": "ToC",
    "feedback_data": [
      {
        "id": "F001",
        "source": "AppStore",
        "user_level": "VIP",
        "content": "反馈内容"
      }
    ],
    "api_key": "your-api-key"
  }'
```

## 📋 依赖要求

### 系统依赖

- **macOS**: `brew install cairo pango gdk-pixbuf libffi`
- **Ubuntu**: `sudo apt-get install libcairo2 libpango-1.0-0 libgdk-pixbuf2.0-0`
- **Windows**: 推荐使用 xhtml2pdf 作为替代

### Python 依赖

见 `requirements.txt`

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🙏 致谢

- [DeepSeek](https://www.deepseek.com/) - AI 模型支持
- [LangChain](https://www.langchain.com/) - LLM 框架
- [FastAPI](https://fastapi.tiangolo.com/) - Web 框架
- [WeasyPrint](https://weasyprint.org/) - PDF 生成

## 📞 支持

如有问题，请查看：
- [API 文档](API_README.md)
- [快速开始指南](QUICK_START.md)
- [前后端对接指南](FRONTEND_INTEGRATION.md)

