# 测试指南

## 后端测试

### 1. 模块导入测试

```bash
cd /Users/guoyaxian/Desktop/pm-agent
python3 -c "from app import app; print('✅ 后端模块导入成功')"
```

### 2. 数据模型测试

```bash
python3 -c "
from models import InputData, ProductInfo, FeedbackItem
product_info = ProductInfo(name='测试', description='测试', mode='ToC')
feedback = FeedbackItem(id='F001', source='测试', user_level='VIP', content='测试')
input_data = InputData(product_info=product_info, feedback_data=[feedback])
print('✅ 数据模型测试通过')
"
```

### 3. API 服务器测试

```bash
# 启动服务器
./start_server.sh

# 在另一个终端测试健康检查
curl http://localhost:8000/health

# 应该返回: {"status":"healthy","message":"API服务运行正常"}
```

### 4. 完整流程测试

使用 `example_usage.py` 进行完整功能测试：

```bash
python3 example_usage.py
```

## 前端测试

### 1. 依赖安装

```bash
cd /Users/guoyaxian/Documents/cursor/pm-agent
npm install
```

### 2. 类型检查

```bash
npm run build
```

### 3. 开发服务器测试

```bash
npm run dev
```

访问 http://localhost:8080 测试界面功能。

### 4. API 连接测试

1. 确保后端服务器运行在 http://localhost:8000
2. 在前端创建 `.env` 文件：
   ```env
   VITE_API_BASE_URL=http://localhost:8000
   VITE_DEEPSEEK_API_KEY=your-api-key
   ```
3. 启动前端开发服务器
4. 在浏览器中测试文件上传和分析功能

## 集成测试

### 完整流程测试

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

3. **测试步骤**
   - 打开浏览器访问 http://localhost:8080
   - 上传一个测试文件（JSON/Excel/Word/PDF）
   - 选择分析模式（ToC/ToB）
   - 点击 "Start Analysis"
   - 等待分析完成
   - 查看分析结果
   - 测试 PDF 导出功能

## 测试数据

可以使用项目中的示例文件：
- `sample_input.json` - JSON 格式示例
- `sample_feedback.xlsx` - Excel 格式示例

## 常见问题

### 后端启动失败

- 检查 Python 版本（需要 3.9+）
- 检查依赖是否安装完整：`pip install -r requirements.txt`
- 检查环境变量配置

### 前端构建失败

- 检查 Node.js 版本（需要 16+）
- 检查依赖是否安装：`npm install`
- 检查 TypeScript 配置

### API 连接失败

- 检查后端服务器是否运行
- 检查 CORS 配置
- 检查环境变量中的 API 地址

### PDF 生成失败

- 检查 WeasyPrint 是否正确安装
- 检查系统依赖（macOS: cairo, pango 等）
- 查看后端日志获取详细错误信息

