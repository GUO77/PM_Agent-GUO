#!/bin/bash

# PM Agent 2.0 推送到比赛仓库脚本

echo "🚀 开始推送到比赛仓库..."
echo ""

# 进入项目目录
cd /Users/guoyaxian/Desktop/pm-agent

# 1. 添加比赛仓库作为远程（如果还没有）
echo "📡 配置远程仓库..."
if git remote | grep -q "competition"; then
    echo "  ✅ competition 远程已存在，更新URL..."
    git remote set-url competition https://github.com/GUO77/PM_Agent-GUO.git
else
    echo "  ➕ 添加 competition 远程..."
    git remote add competition https://github.com/GUO77/PM_Agent-GUO.git
fi

# 2. 显示远程仓库信息
echo ""
echo "📋 当前远程仓库："
git remote -v

# 3. 检查2.0文件夹是否存在
echo ""
if [ -d "2.0" ]; then
    echo "✅ 2.0文件夹存在"
    echo "   文件数量: $(find 2.0 -type f | wc -l | xargs)"
else
    echo "❌ 2.0文件夹不存在，请先创建"
    exit 1
fi

# 4. 检查是否有未提交的更改
echo ""
echo "📝 检查Git状态..."
if [ -n "$(git status --porcelain)" ]; then
    echo "  ⚠️  有未提交的更改："
    git status --short | head -5
    echo ""
    read -p "是否先提交这些更改？(y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        git add .
        git commit -m "chore: 更新文件"
    fi
else
    echo "  ✅ 工作区干净"
fi

# 5. 推送到比赛仓库
echo ""
echo "🚀 推送到比赛仓库..."
echo "   目标: https://github.com/GUO77/PM_Agent-GUO.git"
echo "   分支: main"
echo ""

git push competition main

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ 推送成功！"
    echo "   访问: https://github.com/GUO77/PM_Agent-GUO"
else
    echo ""
    echo "❌ 推送失败，请检查："
    echo "   1. 网络连接是否正常"
    echo "   2. GitHub认证是否有效"
    echo "   3. 是否有推送权限"
fi
