# 🚀 快速开始指南

## 前后端对接已完成！

### ✅ 已完成的工作

1. ✅ 创建了FastAPI后端服务器 (`app.py`)
2. ✅ 配置了CORS支持跨域访问
3. ✅ 创建了完整的API端点
4. ✅ 更新了依赖文件 (`requirements.txt`)
5. ✅ 创建了启动脚本 (`start_server.sh`)
6. ✅ 创建了前端配置示例 (`frontend_config.example.js`)
7. ✅ 创建了详细的对接文档

## 📦 第一步：安装依赖

```bash
cd /Users/guoyaxian/Desktop/pm-agent
pip3 install -r requirements.txt
```

## 🚀 第二步：启动后端服务器

```bash
# 方式1：使用启动脚本（推荐）
./start_server.sh

# 方式2：直接运行
python3 app.py

# 方式3：使用uvicorn
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

启动后访问：
- 📡 API地址: http://localhost:8000
- 📚 API文档: http://localhost:8000/docs

## 🔗 第三步：前端对接

### 1. 找到你的前端项目

你的前端项目应该在桌面的某个GitHub文件夹中。找到后：

```bash
# 例如，如果前端项目在桌面
cd /Users/guoyaxian/Desktop/your-frontend-project
```

### 2. 复制配置文件

```bash
# 将配置文件复制到前端项目
cp /Users/guoyaxian/Desktop/pm-agent/frontend_config.example.js ./src/api/pmAgent.js
```

### 3. 配置环境变量

在前端项目根目录创建 `.env` 文件：

```env
# React项目
REACT_APP_DEEPSEEK_API_KEY=your-api-key
REACT_APP_API_BASE_URL=http://localhost:8000

# Vite项目
VITE_DEEPSEEK_API_KEY=your-api-key
VITE_API_BASE_URL=http://localhost:8000
```

### 4. 在代码中使用

```javascript
import { PMAgentAPI } from './api/pmAgent';

// 处理反馈数据
const result = await PMAgentAPI.processFeedback({
  product_name: '我的产品',
  product_description: '产品描述',
  product_mode: 'ToC',
  feedback_data: [
    {
      id: 'F001',
      source: 'AppStore',
      user_level: 'VIP',
      content: '反馈内容'
    }
  ]
});

// 生成PDF
const pdfBlob = await PMAgentAPI.generatePDF(result.data);
PMAgentAPI.downloadPDF(pdfBlob, 'prd_report.pdf');
```

## 📚 详细文档

- **API文档**: [API_README.md](API_README.md) - 完整的API端点说明
- **对接指南**: [FRONTEND_INTEGRATION.md](FRONTEND_INTEGRATION.md) - 详细的前后端对接说明
- **后端文档**: [READM.md](READM.md) - 后端项目说明

## 🎯 可用的API端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/health` | GET | 健康检查 |
| `/api/process` | POST | 处理反馈数据 |
| `/api/upload` | POST | 上传文件并处理 |
| `/api/generate-pdf` | POST | 生成PDF报告 |
| `/api/process-and-pdf` | POST | 一站式处理并生成PDF |

## 💡 提示

1. **API密钥**：可以通过请求体传递，也可以通过环境变量设置
2. **CORS**：已配置允许所有来源访问（开发环境），生产环境请修改
3. **文件格式**：支持 JSON、Excel、Word、PDF
4. **API文档**：访问 http://localhost:8000/docs 查看交互式API文档

## 🐛 遇到问题？

1. 检查后端是否正常启动
2. 查看API文档：http://localhost:8000/docs
3. 查看详细文档：[FRONTEND_INTEGRATION.md](FRONTEND_INTEGRATION.md)
4. 检查控制台错误信息

## 🎉 开始使用

现在你可以：
1. 启动后端服务器
2. 在前端项目中调用API
3. 处理用户反馈并生成PRD
4. 下载PDF报告

祝使用愉快！🚀

