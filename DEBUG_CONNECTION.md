# 浏览器无法连接后端服务器 - 调试指南

## 快速诊断步骤

### 1. 检查后端服务器状态

```bash
# 检查后端是否运行
cd /Users/guoyaxian/Desktop/pm-agent
./check_connection.sh

# 或手动检查
curl http://localhost:8000/health
```

### 2. 检查前端配置

确认前端 `.env` 文件存在且配置正确：

```bash
cd /Users/guoyaxian/Documents/cursor/pm-agent
cat .env
```

应该包含：
```
VITE_API_BASE_URL=http://localhost:8000
VITE_DEEPSEEK_API_KEY=你的API密钥
```

### 3. 重启前端开发服务器

如果修改了 `.env` 文件，必须重启前端：

```bash
# 停止当前服务器（Ctrl+C）
# 然后重新启动
cd /Users/guoyaxian/Documents/cursor/pm-agent
npm run dev
```

### 4. 检查浏览器控制台

1. 打开浏览器开发者工具（F12）
2. 切换到 "Console" 标签
3. 查看是否有以下错误：
   - `Failed to fetch`
   - `CORS policy`
   - `Network error`
   - `无法连接到后端服务器`

### 5. 检查网络请求

1. 打开浏览器开发者工具（F12）
2. 切换到 "Network" 标签
3. 尝试发送一个请求
4. 查看失败的请求：
   - 状态码是什么？
   - 请求URL是什么？
   - 是否有CORS错误？

## 常见问题及解决方案

### 问题1: CORS错误

**错误信息**: `Access to fetch at 'http://localhost:8000/...' from origin 'http://localhost:8080' has been blocked by CORS policy`

**解决方案**:
- 后端CORS配置已设置为允许所有来源（`allow_origins=["*"]`）
- 如果仍有问题，检查后端是否正常运行
- 确认后端 `app.py` 中的 CORS 配置正确

### 问题2: 连接被拒绝

**错误信息**: `Failed to fetch` 或 `ERR_CONNECTION_REFUSED`

**解决方案**:
1. 确认后端服务器正在运行：
   ```bash
   cd /Users/guoyaxian/Desktop/pm-agent
   ./start_server.sh
   ```
2. 检查端口8000是否被占用：
   ```bash
   lsof -i:8000
   ```
3. 如果端口被占用，停止占用进程或使用其他端口

### 问题3: 前端环境变量未加载

**错误信息**: API_BASE_URL 显示为默认值或未定义

**解决方案**:
1. 确认 `.env` 文件在项目根目录
2. 确认变量名以 `VITE_` 开头
3. 重启前端开发服务器
4. 清除浏览器缓存

### 问题4: 后端服务器崩溃

**错误信息**: 后端响应500错误或连接超时

**解决方案**:
1. 查看后端终端输出，查找错误信息
2. 检查后端日志文件
3. 重启后端服务器
4. 检查依赖是否完整安装

## 测试连接

### 在浏览器中测试

1. 打开 http://localhost:8000/health
   - 应该显示: `{"status":"healthy","message":"API服务运行正常"}`

2. 打开 http://localhost:8000/docs
   - 应该显示 Swagger API 文档页面

### 使用 curl 测试

```bash
# 健康检查
curl http://localhost:8000/health

# 测试API端点
curl -X POST http://localhost:8000/api/process \
  -H "Content-Type: application/json" \
  -d '{"feedback_data": [], "product_name": "test", "product_description": "test"}'
```

## 前端自动诊断

前端代码已添加自动连接测试，在开发环境下会在控制台显示：
- ✅ 后端连接正常
- ❌ 后端连接失败（带详细错误信息）

## 如果问题仍然存在

1. 检查防火墙设置
2. 检查代理设置
3. 尝试使用 `127.0.0.1` 代替 `localhost`
4. 检查是否有其他服务占用端口
5. 查看完整的错误堆栈信息

## 联系支持

如果以上步骤都无法解决问题，请提供：
1. 浏览器控制台的完整错误信息
2. 后端服务器的日志输出
3. 网络请求的详细信息（从Network标签）
4. 执行 `./check_connection.sh` 的输出结果
