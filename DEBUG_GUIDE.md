# 调试指南

## 🔍 问题排查步骤

### 1. 检查后端服务器

```bash
# 检查后端是否运行
lsof -ti:8000 && echo "✅ 后端正在运行" || echo "❌ 后端未运行"

# 测试健康检查
curl http://localhost:8000/health

# 如果后端未运行，启动它
cd /Users/guoyaxian/Desktop/pm-agent
./start_server.sh
```

### 2. 检查前端配置

**检查环境变量**:
```bash
cd /Users/guoyaxian/Documents/cursor/pm-agent
cat .env
```

应该包含：
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_DEEPSEEK_API_KEY=your-api-key
```

**检查浏览器控制台**:
1. 打开浏览器开发者工具 (F12)
2. 查看 Console 标签
3. 查看 Network 标签，检查API请求

### 3. 使用测试脚本

```bash
cd /Users/guoyaxian/Desktop/pm-agent

# 设置API密钥
export DEEPSEEK_API_KEY="your-api-key"

# 运行测试
python3 test_api.py
```

### 4. 常见问题

#### 问题1: 无法连接到后端

**症状**: 浏览器控制台显示网络错误

**解决**:
1. 确保后端服务器正在运行
2. 检查 `VITE_API_BASE_URL` 配置
3. 检查防火墙设置
4. 检查CORS配置

#### 问题2: API密钥错误

**症状**: 返回 400 错误，提示"API密钥未提供"

**解决**:
1. 检查 `.env` 文件中的 `VITE_DEEPSEEK_API_KEY`
2. 或检查后端环境变量 `DEEPSEEK_API_KEY`
3. 确保API密钥正确

#### 问题3: 文件上传失败

**症状**: 上传后没有响应或返回错误

**解决**:
1. 检查文件格式是否支持（.json, .xlsx, .xls, .docx, .doc, .pdf）
2. 检查文件大小（建议 < 10MB）
3. 查看后端日志获取详细错误

#### 问题4: 分析结果为空

**症状**: 上传成功但没有分析结果

**解决**:
1. 检查上传的文件格式是否正确
2. 检查文件内容是否符合要求
3. 查看后端日志
4. 检查API密钥是否有效

## 🛠️ 调试工具

### 浏览器开发者工具

1. **Console**: 查看JavaScript错误和日志
2. **Network**: 查看API请求和响应
3. **Application**: 查看存储的配置

### 后端日志

后端服务器会输出详细日志，包括：
- 请求信息
- 处理步骤
- 错误堆栈

### 测试脚本

使用 `test_api.py` 测试各个API端点：

```bash
python3 test_api.py
```

## 📝 调试检查清单

- [ ] 后端服务器正在运行（端口8000）
- [ ] 前端环境变量配置正确
- [ ] API密钥已设置
- [ ] 浏览器控制台无错误
- [ ] 网络请求正常（Network标签）
- [ ] 文件格式支持
- [ ] 文件内容格式正确

## 🔗 相关文档

- [API文档](API_README.md)
- [故障排除](TROUBLESHOOTING.md)
- [测试指南](TESTING.md)
