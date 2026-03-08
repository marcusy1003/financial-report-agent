#!/bin/bash

# 财报智能处理 Agent 启动脚本

echo "🚀 启动财报智能处理 Agent..."

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到Python3，请先安装Python 3.8+"
    exit 1
fi

# 检查依赖
echo "📦 检查依赖..."
pip install -q -r requirements.txt

# 启动Streamlit
echo "🌐 正在启动Web界面..."
echo "📍 访问地址: http://localhost:8501"
echo ""

streamlit run app.py --server.port 8501 --server.address localhost
