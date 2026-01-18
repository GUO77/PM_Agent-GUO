#!/bin/bash

# DeepSeek PM Agent - API密钥配置脚本

echo "🔑 DeepSeek API 密钥配置"
echo "=========================="
echo ""

# 检查是否已有API密钥
if [ -n "$DEEPSEEK_API_KEY" ] && [ "$DEEPSEEK_API_KEY" != "your-api-key" ]; then
    echo "✅ 检测到环境变量 DEEPSEEK_API_KEY 已设置"
    echo "   当前值: ${DEEPSEEK_API_KEY:0:10}..."
    read -p "是否要更新？(y/n): " update
    if [ "$update" != "y" ]; then
        echo "保持当前配置"
        exit 0
    fi
fi

echo ""
echo "请选择配置方式："
echo "1. 从环境变量设置（当前终端会话）"
echo "2. 创建 .env 文件（持久化配置）"
echo "3. 查看配置指南"
read -p "请选择 (1/2/3): " choice

case $choice in
    1)
        read -p "请输入你的 DeepSeek API 密钥: " api_key
        if [ -z "$api_key" ] || [ "$api_key" = "your-api-key" ]; then
            echo "❌ 错误: 不能使用占位符，请输入真实的API密钥"
            exit 1
        fi
        export DEEPSEEK_API_KEY="$api_key"
        echo ""
        echo "✅ API密钥已设置（仅当前终端会话有效）"
        echo "   要永久保存，请选择选项2或添加到 ~/.zshrc"
        echo ""
        echo "现在可以运行: ./start_server.sh"
        ;;
    2)
        read -p "请输入你的 DeepSeek API 密钥: " api_key
        if [ -z "$api_key" ] || [ "$api_key" = "your-api-key" ]; then
            echo "❌ 错误: 不能使用占位符，请输入真实的API密钥"
            exit 1
        fi
        
        # 创建或更新 .env 文件
        if [ -f .env ]; then
            # 更新现有 .env 文件
            if grep -q "DEEPSEEK_API_KEY" .env; then
                sed -i '' "s/DEEPSEEK_API_KEY=.*/DEEPSEEK_API_KEY=$api_key/" .env
            else
                echo "DEEPSEEK_API_KEY=$api_key" >> .env
            fi
        else
            # 创建新的 .env 文件
            cat > .env << EOF
DEEPSEEK_API_KEY=$api_key
DEEPSEEK_API_BASE_URL=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-chat
API_HOST=0.0.0.0
API_PORT=8000
EOF
        fi
        
        echo ""
        echo "✅ .env 文件已创建/更新"
        echo "   注意: .env 文件已添加到 .gitignore，不会被提交到代码仓库"
        echo ""
        echo "现在可以运行: ./start_server.sh"
        ;;
    3)
        echo ""
        echo "📖 配置指南："
        echo ""
        echo "1. 获取 API 密钥："
        echo "   - 访问 https://www.deepseek.com/"
        echo "   - 注册/登录账号"
        echo "   - 进入 API 管理页面创建密钥"
        echo ""
        echo "2. 配置方式："
        echo "   - 环境变量: export DEEPSEEK_API_KEY='sk-your-key'"
        echo "   - .env 文件: 创建 .env 文件并添加 DEEPSEEK_API_KEY=sk-your-key"
        echo ""
        echo "3. 验证配置："
        echo "   - 运行: python3 test_api.py"
        echo ""
        echo "详细说明请查看: API_KEY_SETUP.md"
        ;;
    *)
        echo "❌ 无效选择"
        exit 1
        ;;
esac
