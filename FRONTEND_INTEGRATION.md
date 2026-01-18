# 前后端对接指南

## 📋 目录

1. [后端启动](#后端启动)
2. [前端配置](#前端配置)
3. [API调用示例](#api调用示例)
4. [常见问题](#常见问题)

## 🚀 后端启动

### 方式1：使用启动脚本（推荐）

```bash
cd /Users/guoyaxian/Desktop/pm-agent
chmod +x start_server.sh
./start_server.sh
```

### 方式2：直接运行

```bash
cd /Users/guoyaxian/Desktop/pm-agent
python3 app.py
```

### 方式3：使用uvicorn

```bash
cd /Users/guoyaxian/Desktop/pm-agent
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

启动成功后，你会看到：
- 📡 API地址: http://localhost:8000
- 📚 API文档: http://localhost:8000/docs

## ⚙️ 前端配置

### 1. 环境变量配置

在你的前端项目中创建 `.env` 文件（React）或 `.env.local`（Vite）：

```env
# React
REACT_APP_DEEPSEEK_API_KEY=your-api-key
REACT_APP_API_BASE_URL=http://localhost:8000

# Vite
VITE_DEEPSEEK_API_KEY=your-api-key
VITE_API_BASE_URL=http://localhost:8000
```

### 2. 安装依赖（如果需要）

前端通常不需要额外依赖，直接使用 `fetch` API即可。

### 3. 复制配置文件

将 `frontend_config.example.js` 复制到你的前端项目中，并根据实际情况修改：

```bash
# 在你的前端项目目录中
cp /Users/guoyaxian/Desktop/pm-agent/frontend_config.example.js ./src/api/pmAgent.js
```

## 📡 API调用示例

### React 组件示例

```jsx
import React, { useState } from 'react';
import { PMAgentAPI } from './api/pmAgent';

function PMAgentForm() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const formData = {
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
      };

      const response = await PMAgentAPI.processFeedback(formData);
      setResult(response.data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadPDF = async () => {
    if (!result) return;

    try {
      const blob = await PMAgentAPI.generatePDF(result);
      PMAgentAPI.downloadPDF(blob, 'prd_report.pdf');
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div>
      <form onSubmit={handleSubmit}>
        {/* 表单内容 */}
        <button type="submit" disabled={loading}>
          {loading ? '处理中...' : '提交'}
        </button>
      </form>

      {error && <div className="error">{error}</div>}

      {result && (
        <div>
          <h3>处理结果</h3>
          <pre>{JSON.stringify(result, null, 2)}</pre>
          <button onClick={handleDownloadPDF}>下载PDF</button>
        </div>
      )}
    </div>
  );
}

export default PMAgentForm;
```

### Vue 组件示例

```vue
<template>
  <div>
    <form @submit.prevent="handleSubmit">
      <!-- 表单内容 -->
      <button type="submit" :disabled="loading">
        {{ loading ? '处理中...' : '提交' }}
      </button>
    </form>

    <div v-if="error" class="error">{{ error }}</div>

    <div v-if="result">
      <h3>处理结果</h3>
      <pre>{{ JSON.stringify(result, null, 2) }}</pre>
      <button @click="handleDownloadPDF">下载PDF</button>
    </div>
  </div>
</template>

<script>
import { PMAgentAPI } from './api/pmAgent';

export default {
  data() {
    return {
      loading: false,
      result: null,
      error: null
    };
  },
  methods: {
    async handleSubmit() {
      this.loading = true;
      this.error = null;

      try {
        const formData = {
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
          api_key: import.meta.env.VITE_DEEPSEEK_API_KEY
        };

        const response = await PMAgentAPI.processFeedback(formData);
        this.result = response.data;
      } catch (err) {
        this.error = err.message;
      } finally {
        this.loading = false;
      }
    },
    async handleDownloadPDF() {
      if (!this.result) return;

      try {
        const blob = await PMAgentAPI.generatePDF(this.result);
        PMAgentAPI.downloadPDF(blob, 'prd_report.pdf');
      } catch (err) {
        this.error = err.message;
      }
    }
  }
};
</script>
```

### 文件上传示例

```jsx
function FileUploadForm() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
  };

  const handleUpload = async () => {
    if (!file) return;

    setLoading(true);
    try {
      const result = await PMAgentAPI.uploadAndProcess(file, {
        name: '我的产品',
        description: '产品描述',
        mode: 'ToC',
        api_key: process.env.REACT_APP_DEEPSEEK_API_KEY
      });
      console.log('处理结果:', result);
    } catch (error) {
      console.error('上传失败:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <input type="file" onChange={handleFileChange} accept=".json,.xlsx,.xls,.docx,.doc,.pdf" />
      <button onClick={handleUpload} disabled={!file || loading}>
        {loading ? '上传中...' : '上传并处理'}
      </button>
    </div>
  );
}
```

## 🔧 常见问题

### 1. CORS错误

**问题**：前端请求时出现CORS错误

**解决**：
- 确保后端已启动
- 检查后端CORS配置（`app.py`中的`allow_origins`）
- 开发环境可以设置为`["*"]`，生产环境应指定具体域名

### 2. API密钥问题

**问题**：提示API密钥未提供

**解决**：
- 在请求中提供`api_key`字段
- 或设置环境变量`DEEPSEEK_API_KEY`
- 前端可以通过环境变量传递（注意安全性）

### 3. 文件上传失败

**问题**：文件上传后处理失败

**解决**：
- 检查文件格式是否支持（.json, .xlsx, .xls, .docx, .doc, .pdf）
- 检查文件大小（默认限制100MB）
- 查看后端日志获取详细错误信息

### 4. PDF生成失败

**问题**：PDF生成时出错

**解决**：
- 确保后端WeasyPrint库已正确安装
- 检查传入的数据格式是否正确
- 查看后端日志获取详细错误信息

### 5. 端口被占用

**问题**：8000端口已被占用

**解决**：
```bash
# 修改端口
export API_PORT=8001
python3 app.py

# 或直接指定
uvicorn app:app --host 0.0.0.0 --port 8001
```

## 📝 下一步

1. 启动后端服务器
2. 在前端项目中配置API地址
3. 使用提供的示例代码开始集成
4. 根据实际需求调整API调用逻辑

## 🔗 相关文档

- [API文档](API_README.md) - 详细的API端点说明
- [后端README](READM.md) - 后端项目说明
- [FastAPI文档](https://fastapi.tiangolo.com/) - FastAPI官方文档

