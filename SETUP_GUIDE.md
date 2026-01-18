# 快速配置指南

## 第一步：克隆项目

```bash
git clone https://github.com/GUO77/PM_Agent-GUO.git
cd PM_Agent-GUO
```

## 第二步：安装依赖

```bash
pip install -r requirements.txt
```

## 第三步：配置API密钥

**必须步骤**：复制示例配置文件并填入你的API密钥

```bash
cp .env.example .env
```

然后编辑 `.env` 文件，至少需要配置：

```bash
DEEPSEEK_API_KEY=你的API密钥
DEEPSEEK_API_BASE_URL=https://router.shengsuanyun.com/api/v1
DEEPSEEK_MODEL=deepseek/deepseek-v3.2-think
```

## 第四步：启动服务器

```bash
python3 main.py
```

## 第五步：测试

访问 http://localhost:8000/docs 查看API文档并测试接口。

或使用测试脚本：

```bash
export DEEPSEEK_API_KEY=你的API密钥
python3 test_api_example.py
```

## 常见问题

### Q: 如何获取API密钥？
A: 
- 如果使用胜算云平台：从胜算云控制台获取
- 如果使用官方API：从 DeepSeek 官网获取

### Q: 模型名称是什么？
A:
- 胜算云平台：`deepseek/deepseek-v3.2-think`
- 官方API：可能是 `deepseek-chat` 或其他，请查看API文档

### Q: 启动失败怎么办？
A:
1. 检查是否安装了所有依赖：`pip install -r requirements.txt`
2. 检查API密钥是否正确配置
3. 检查端口8000是否被占用：`lsof -ti:8000`
4. 查看错误日志获取详细信息

### Q: 如何测试API？
A:
1. 访问 http://localhost:8000/docs 使用Swagger UI测试
2. 使用项目中的 `test_api_example.py` 脚本
3. 使用curl命令（见 README.md）
