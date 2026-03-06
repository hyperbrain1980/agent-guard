#!/bin/bash

# AgentGuard 快速启动脚本

set -e

echo "🛡️  AgentGuard 快速启动"
echo ""

# 检查 Python 版本
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✅ Python 版本：$python_version"

# 创建虚拟环境（如果不存在）
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo "📥 安装依赖..."
pip install -q -r requirements.txt

# 初始化配置
if [ ! -f "config.yaml" ]; then
    echo "⚙️  创建默认配置..."
    agent-guard init
fi

# 启动服务
echo ""
echo "🚀 启动 AgentGuard 服务..."
echo ""
echo "📊 仪表盘：http://localhost:8000/dashboard"
echo "📚 API 文档：http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

agent-guard start --debug
