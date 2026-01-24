# API密钥配置指南

## 🔑 问题诊断

根据错误信息：
```
Authentication Fails, Your api key: ****-key is invalid
```

**原因**: 使用了占位符 `"your-api-key"`，需要替换为真实的 DeepSeek API 密钥。

## 📝 获取 DeepSeek API 密钥

### 方法1: 从 DeepSeek 官网获取

1. 访问 [DeepSeek 官网](https://www.deepseek.com/)
2. 注册/登录账号
3. 进入 API 管理页面
4. 创建新的 API 密钥
5. 复制密钥（格式类似：`sk-xxxxxxxxxxxxx`）

### 方法2: 使用已有的密钥

如果你已经有 DeepSeek API 密钥，直接使用即可。

## ⚙️ 配置 API 密钥

### 方式1: 环境变量（推荐）

**后端配置**:
```bash
# 临时设置（当前终端会话）
export DEEPSEEK_API_KEY="sk-your-real-api-key-here"

# 永久设置（添加到 ~/.zshrc 或 ~/.bashrc）
echo 'export DEEPSEEK_API_KEY="sk-your-real-api-key-here"' >> ~/.zshrc
source ~/.zshrc
```

**前端配置**:
创建或编辑 `.env` 文件：
```bash
cd /Users/guoyaxian/Documents/cursor/pm-agent
echo "VITE_DEEPSEEK_API_KEY=sk-your-real-api-key-here" >> .env
```

### 方式2: .env 文件（后端）

```bash
cd /Users/guoyaxian/Desktop/pm-agent

# 创建 .env 文件
cat > .env << EOF
DEEPSEEK_API_KEY=sk-your-real-api-key-here
DEEPSEEK_API_BASE_URL=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-chat
EOF
```

### 方式3: 在请求中传递（前端）

前端可以在上传文件时传递 API 密钥（不推荐，安全性较低）。

## ✅ 验证配置

### 测试后端配置

```bash
# 设置API密钥
export DEEPSEEK_API_KEY="sk-your-real-api-key-here"

# 运行测试
python3 test_api.py
```

应该看到：
- ✅ 健康检查通过
- ✅ 文件上传成功（或至少不是401错误）
- ✅ 处理成功

### 测试前端配置

1. 确保 `.env` 文件中有正确的 `VITE_DEEPSEEK_API_KEY`
2. 重启前端开发服务器
3. 在浏览器中测试上传文件

## 🔒 安全提示

1. **不要提交密钥到代码仓库**
   - `.env` 文件已在 `.gitignore` 中
   - 不要将密钥硬编码在代码中

2. **使用环境变量**
   - 开发环境：使用 `.env` 文件
   - 生产环境：使用服务器环境变量

3. **密钥格式**
   - DeepSeek API 密钥通常以 `sk-` 开头
   - 长度约 40-50 个字符

## 🐛 常见问题

### Q: 仍然显示 "invalid api key"

**A**: 
1. 检查密钥是否正确复制（没有多余空格）
2. 检查密钥是否完整
3. 确认密钥是否有效（未过期）
4. 重启服务器使环境变量生效

### Q: 如何检查环境变量是否设置？

**A**:
```bash
# 检查后端环境变量
echo $DEEPSEEK_API_KEY

# 检查前端环境变量（需要重启服务器后）
# 在浏览器控制台查看 API 配置日志
```

### Q: 前端如何传递 API 密钥？

**A**: 
前端可以通过两种方式：
1. 环境变量（推荐）：`VITE_DEEPSEEK_API_KEY`
2. 请求参数：在 `uploadAndProcess` 函数中传递 `api_key`

## 📞 获取帮助

如果仍然无法解决：
1. 确认 API 密钥格式正确
2. 检查 DeepSeek 账户状态
3. 查看 [调试指南](DEBUG_GUIDE.md)
4. 查看后端日志获取详细错误
