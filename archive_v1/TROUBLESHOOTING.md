# 故障排除指南

## 后端启动问题

### 问题1: 端口被占用 (Address already in use)

**错误信息**:
```
ERROR: [Errno 48] Address already in use
```

**原因**: 8000端口已被其他进程占用

**解决方案**:

**方法1: 使用更新后的启动脚本（推荐）**
```bash
./start_server.sh
```
脚本会自动检测并关闭占用端口的进程。

**方法2: 手动关闭占用端口的进程**
```bash
# 查找占用8000端口的进程
lsof -ti:8000

# 关闭进程
lsof -ti:8000 | xargs kill -9
```

**方法3: 使用其他端口**
```bash
# 修改启动命令
python3 -m uvicorn app:app --host 0.0.0.0 --port 8001

# 或设置环境变量
export API_PORT=8001
python3 app.py
```

### 问题2: 模块导入错误

**错误信息**:
```
ModuleNotFoundError: No module named 'xxx'
```

**解决方案**:
```bash
# 安装依赖
pip install -r requirements.txt

# 或安装特定模块
pip install fastapi uvicorn
```

### 问题3: WeasyPrint 库加载失败

**错误信息**:
```
WeasyPrint could not import some external libraries
```

**解决方案**:

**macOS**:
```bash
brew install cairo pango gdk-pixbuf libffi
```

**Ubuntu**:
```bash
sudo apt-get install libcairo2 libpango-1.0-0 libgdk-pixbuf2.0-0
```

**注意**: 我们已经修复了 macOS 上的库加载问题，如果仍有问题，请检查 `/opt/homebrew/lib` 目录。

### 问题4: API密钥未配置

**错误信息**:
```
API密钥未提供
```

**解决方案**:
```bash
# 方法1: 环境变量
export DEEPSEEK_API_KEY="your-api-key"

# 方法2: 创建 .env 文件
echo "DEEPSEEK_API_KEY=your-api-key" > .env
```

## 前端启动问题

### 问题1: vite: command not found

**原因**: 依赖未安装

**解决方案**:
```bash
npm install
```

### 问题2: 端口被占用

**解决方案**:
修改 `vite.config.ts` 中的端口号：
```typescript
server: {
  port: 8081,  // 改为其他端口
}
```

### 问题3: 无法连接到后端API

**解决方案**:
1. 确保后端服务器正在运行
2. 检查 `.env` 文件中的 `VITE_API_BASE_URL` 配置
3. 检查浏览器控制台的 CORS 错误

## 常见错误代码

### 500 Internal Server Error

- 检查后端日志
- 检查 API 密钥是否正确
- 检查数据格式是否正确

### 400 Bad Request

- 检查请求参数
- 检查文件格式是否支持
- 检查必填字段是否提供

### 404 Not Found

- 检查 API 端点路径
- 检查后端服务器是否运行
- 检查路由配置

## 调试技巧

### 查看后端日志

后端服务器会输出详细的日志信息，包括：
- 请求信息
- 错误堆栈
- 处理时间

### 查看前端控制台

浏览器开发者工具（F12）可以查看：
- 网络请求
- JavaScript 错误
- 控制台日志

### 测试 API

使用 curl 或 Postman 测试 API：
```bash
# 健康检查
curl http://localhost:8000/health

# 查看 API 文档
open http://localhost:8000/docs
```

## 获取帮助

如果问题仍未解决：
1. 查看项目文档
2. 检查 GitHub Issues
3. 查看错误日志
4. 提供详细的错误信息
