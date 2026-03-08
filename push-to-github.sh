#!/bin/bash

# GitHub 仓库推送脚本

echo "📦 准备推送代码到 GitHub..."

# 检查 git
cd ~/financial-report-agent

# 初始化仓库
git init

# 添加所有文件
git add .

# 提交
git commit -m "Initial commit: 财报智能处理 Agent v1.0"

# 创建 main 分支
git branch -M main

echo ""
echo "⚠️ 请先完成以下步骤："
echo ""
echo "1. 访问 https://github.com/new 创建仓库"
echo "   - Repository name: financial-report-agent"
echo "   - 选择 Public"
echo "   - 不要勾选 README 或 .gitignore"
echo "   - 点击 Create repository"
echo ""
echo "2. 创建完成后，复制你的用户名，运行："
echo "   git remote add origin https://github.com/你的用户名/financial-report-agent.git"
echo ""
echo "3. 然后推送代码："
echo "   git push -u origin main"
echo ""
