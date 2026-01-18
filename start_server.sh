#!/bin/bash

# DeepSeek PM Agent - API服务器启动脚本

echo "🚀 启动 DeepSeek PM Agent API 服务器..."
echo ""

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 python3"
    exit 1
fi

# 检查依赖
echo "📦 检查依赖..."
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "⚠️  未安装FastAPI，正在安装依赖..."
    pip3 install -r requirements.txt
fi

# 检查API密钥
if [ -z "$DEEPSEEK_API_KEY" ] || [ "$DEEPSEEK_API_KEY" = "your-api-key" ]; then
    echo "⚠️  警告: 未设置 DEEPSEEK_API_KEY 或使用了占位符"
    echo "   请运行以下命令配置API密钥:"
    echo "   ./SETUP_API_KEY.sh"
    echo "   或手动设置:"
    echo "   export DEEPSEEK_API_KEY='sk-your-real-api-key'"
    echo ""
    echo "   详细说明请查看: API_KEY_SETUP.md"
    echo ""
fi

# 检查端口占用
PORT=8000
if lsof -ti:$PORT > /dev/null 2>&1; then
    echo "⚠️  端口 $PORT 已被占用"
    echo "   正在尝试关闭占用端口的进程..."
    lsof -ti:$PORT | xargs kill -9 2>/dev/null
    sleep 1
    if lsof -ti:$PORT > /dev/null 2>&1; then
        echo "❌ 无法关闭占用端口的进程，请手动关闭或使用其他端口"
        echo "   可以使用以下命令查看占用端口的进程:"
        echo "   lsof -i:$PORT"
        exit 1
    else
        echo "✅ 已关闭占用端口的进程"
    fi
fi

# 启动服务器
echo "🌐 启动服务器..."
echo "📡 API地址: http://localhost:$PORT"
echo "📚 API文档: http://localhost:$PORT/docs"
echo ""

python3 -m uvicorn app:app --host 0.0.0.0 --port $PORT --reload

