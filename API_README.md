# DeepSeek PM Agent - API 使用文档

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 设置环境变量（可选）

```bash
export DEEPSEEK_API_KEY="your-api-key"
export DEEPSEEK_API_BASE_URL="https://api.deepseek.com/v1"  # 可选
export DEEPSEEK_MODEL="deepseek-chat"  # 可选
```

### 3. 启动服务器

**方式1：使用启动脚本**
```bash
chmod +x start_server.sh
./start_server.sh
```

**方式2：直接使用Python**
```bash
python3 app.py
```

**方式3：使用uvicorn**
```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

### 4. 访问API文档

启动后访问：http://localhost:8000/docs

## 📡 API端点

### 1. 健康检查

```http
GET /health
```

**响应：**
```json
{
  "status": "healthy",
  "message": "API服务运行正常"
}
```

### 2. 处理反馈数据

```http
POST /api/process
Content-Type: application/json
```

**请求体：**
```json
{
  "product_name": "产品名称",
  "product_description": "产品描述",
  "product_mode": "ToC",  // 或 "ToB"
  "feedback_data": [
    {
      "id": "F001",
      "source": "AppStore",
      "user_level": "VIP",
      "content": "反馈内容"
    }
  ],
  "api_key": "your-api-key",  // 可选，也可通过环境变量设置
  "base_url": "https://api.deepseek.com/v1",  // 可选
  "model": "deepseek-chat"  // 可选
}
```

**响应：**
```json
{
  "success": true,
  "data": {
    "product_mode": "ToC",
    "analysis_summary": [...],
    "generated_prd": {...},
    "thinking_process": [...]
  },
  "message": "处理成功"
}
```

### 3. 上传文件处理

```http
POST /api/upload
Content-Type: multipart/form-data
```

**表单字段：**
- `file`: 文件（支持 .json, .xlsx, .xls, .docx, .doc, .pdf）
- `product_name`: 产品名称
- `product_description`: 产品描述
- `product_mode`: 产品模式（ToC/ToB）
- `api_key`: API密钥（可选）
- `base_url`: API基础URL（可选）
- `model`: 模型名称（可选）

**响应：** 同 `/api/process`

### 4. 生成PDF报告

```http
POST /api/generate-pdf
Content-Type: application/json
```

**请求体：** FinalOutput的字典格式数据

**响应：** PDF文件

### 5. 一站式处理（处理+生成PDF）

```http
POST /api/process-and-pdf
Content-Type: application/json
```

**请求体：** 同 `/api/process`

**响应：** PDF文件

## 🔧 前端集成示例

### JavaScript/TypeScript (Fetch API)

```javascript
// 处理反馈数据
async function processFeedback(data) {
  const response = await fetch('http://localhost:8000/api/process', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      product_name: data.productName,
      product_description: data.productDescription,
      product_mode: data.productMode,
      feedback_data: data.feedbackData,
      api_key: data.apiKey  // 或从环境变量读取
    })
  });
  
  const result = await response.json();
  return result;
}

// 上传文件
async function uploadFile(file, productInfo) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('product_name', productInfo.name);
  formData.append('product_description', productInfo.description);
  formData.append('product_mode', productInfo.mode);
  formData.append('api_key', productInfo.apiKey);
  
  const response = await fetch('http://localhost:8000/api/upload', {
    method: 'POST',
    body: formData
  });
  
  const result = await response.json();
  return result;
}

// 生成PDF
async function generatePDF(resultData) {
  const response = await fetch('http://localhost:8000/api/generate-pdf', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(resultData)
  });
  
  const blob = await response.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'prd_report.pdf';
  a.click();
}
```

### React 示例

```jsx
import { useState } from 'react';

function PMAgentForm() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  
  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const response = await fetch('http://localhost:8000/api/process', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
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
          ],
          api_key: process.env.REACT_APP_DEEPSEEK_API_KEY
        })
      });
      
      const data = await response.json();
      setResult(data);
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <form onSubmit={handleSubmit}>
      {/* 表单内容 */}
      <button type="submit" disabled={loading}>
        {loading ? '处理中...' : '提交'}
      </button>
    </form>
  );
}
```

## 🌐 CORS配置

当前配置允许所有来源访问（开发环境）。生产环境建议修改 `app.py` 中的CORS配置：

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend-domain.com"],  # 指定前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 📝 注意事项

1. **API密钥安全**：生产环境不要在前端代码中硬编码API密钥，建议通过环境变量或后端代理
2. **文件大小限制**：默认文件上传大小限制为100MB，可在uvicorn配置中调整
3. **并发处理**：当前为单线程处理，大量请求时建议使用队列系统
4. **错误处理**：所有API端点都包含错误处理，会返回详细的错误信息

## 🔍 调试

1. 查看API文档：http://localhost:8000/docs
2. 查看日志：服务器启动时会输出详细日志
3. 测试端点：使用 `/health` 端点检查服务状态

## 📞 支持

如有问题，请查看：
- API文档：http://localhost:8000/docs
- 项目README：README.md

