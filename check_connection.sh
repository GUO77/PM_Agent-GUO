#!/bin/bash

# 后端连接诊断脚本

echo "🔍 检查后端服务器连接状态..."
echo ""

# 1. 检查端口是否监听
echo "1. 检查端口8000是否监听..."
if lsof -ti:8000 > /dev/null 2>&1; then
    echo "   ✅ 端口8000已被占用（服务器可能正在运行）"
    lsof -i:8000 | grep LISTEN
else
    echo "   ❌ 端口8000未被占用（服务器可能未启动）"
fi
echo ""

# 2. 检查健康检查端点
echo "2. 检查健康检查端点..."
HEALTH_RESPONSE=$(curl -s http://localhost:8000/health 2>&1)
if echo "$HEALTH_RESPONSE" | grep -q "healthy"; then
    echo "   ✅ 健康检查通过"
    echo "   响应: $HEALTH_RESPONSE"
else
    echo "   ❌ 健康检查失败"
    echo "   响应: $HEALTH_RESPONSE"
fi
echo ""

# 3. 检查API文档
echo "3. 检查API文档端点..."
DOCS_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/docs)
if [ "$DOCS_RESPONSE" = "200" ]; then
    echo "   ✅ API文档可访问 (http://localhost:8000/docs)"
else
    echo "   ❌ API文档不可访问 (HTTP $DOCS_RESPONSE)"
fi
echo ""

# 4. 检查前端配置
echo "4. 检查前端配置..."
if [ -f "/Users/guoyaxian/Documents/cursor/pm-agent/.env" ]; then
    echo "   ✅ 找到前端.env文件"
    echo "   配置内容:"
    grep "VITE_API_BASE_URL" /Users/guoyaxian/Documents/cursor/pm-agent/.env || echo "   ⚠️  未找到VITE_API_BASE_URL"
else
    echo "   ❌ 未找到前端.env文件"
fi
echo ""

# 5. 测试API端点
echo "5. 测试API端点..."
echo "   测试 /api/process (需要完整参数)..."
TEST_RESPONSE=$(curl -s -X POST http://localhost:8000/api/process \
    -H "Content-Type: application/json" \
    -d '{"feedback_data": [], "product_name": "test", "product_description": "test"}' 2>&1)
if echo "$TEST_RESPONSE" | grep -q "detail\|error\|success"; then
    echo "   ✅ API端点响应正常"
    echo "   响应: ${TEST_RESPONSE:0:100}..."
else
    echo "   ⚠️  API端点响应异常"
    echo "   响应: $TEST_RESPONSE"
fi
echo ""

echo "📋 诊断完成！"
echo ""
echo "💡 如果服务器未运行，请执行:"
echo "   cd /Users/guoyaxian/Desktop/pm-agent"
echo "   ./start_server.sh"
echo ""
echo "💡 如果前端无法连接，请检查:"
echo "   1. 浏览器控制台的错误信息"
echo "   2. 前端.env文件中的VITE_API_BASE_URL配置"
echo "   3. 浏览器是否阻止了跨域请求（CORS）"
