# 快速修复指南

## 🚨 流程没有跑通 - 排查步骤

### 步骤1: 确保后端运行

```bash
cd /Users/guoyaxian/Desktop/pm-agent

# 检查后端是否运行
lsof -ti:8000 && echo "✅ 后端运行中" || echo "❌ 后端未运行"

# 如果未运行，启动它
./start_server.sh
```

### 步骤2: 检查API密钥

```bash
# 后端需要API密钥
export DEEPSEEK_API_KEY="your-api-key"

# 或创建 .env 文件
echo "DEEPSEEK_API_KEY=your-api-key" > .env
```

### 步骤3: 测试后端API

```bash
# 运行测试脚本
python3 test_api.py
```

### 步骤4: 检查前端配置

```bash
cd /Users/guoyaxian/Documents/cursor/pm-agent

# 检查环境变量
cat .env

# 应该包含：
# VITE_API_BASE_URL=http://localhost:8000
# VITE_DEEPSEEK_API_KEY=your-api-key
```

### 步骤5: 查看浏览器控制台

1. 打开浏览器开发者工具 (F12)
2. 查看 Console 标签 - 现在有详细的日志输出
3. 查看 Network 标签 - 检查API请求

### 步骤6: 常见问题修复

#### 问题: "无法连接到后端服务器"

**解决**:
1. 确保后端正在运行
2. 检查 `VITE_API_BASE_URL` 是否正确
3. 检查防火墙/网络设置

#### 问题: "API密钥未提供"

**解决**:
1. 在前端 `.env` 文件中设置 `VITE_DEEPSEEK_API_KEY`
2. 或在后端 `.env` 文件中设置 `DEEPSEEK_API_KEY`
3. 重启服务器

#### 问题: "分析结果为空"

**解决**:
1. 检查上传的文件格式是否正确
2. 检查文件内容是否符合要求
3. 查看后端日志获取详细错误

## 🔍 调试信息

现在前端会输出详细的调试信息到浏览器控制台：

- 📤 文件上传开始
- 📡 API请求信息
- 📥 API响应信息
- ✅ 数据转换成功
- ❌ 错误详情

## 📝 完整测试流程

1. **启动后端**
   ```bash
   cd /Users/guoyaxian/Desktop/pm-agent
   ./start_server.sh
   ```

2. **启动前端**
   ```bash
   cd /Users/guoyaxian/Documents/cursor/pm-agent
   npm run dev
   ```

3. **打开浏览器**
   - 访问 http://localhost:8080
   - 打开开发者工具 (F12)
   - 查看 Console 标签

4. **上传文件测试**
   - 上传 `sample_input.json` 或 `sample_feedback.xlsx`
   - 选择分析模式
   - 点击 "Start Analysis"
   - 查看控制台日志

5. **检查结果**
   - 如果成功：会显示分析结果
   - 如果失败：查看控制台错误信息

## 🆘 仍然无法解决？

1. 查看 [调试指南](DEBUG_GUIDE.md)
2. 查看 [故障排除](TROUBLESHOOTING.md)
3. 运行测试脚本: `python3 test_api.py`
4. 检查后端日志输出
