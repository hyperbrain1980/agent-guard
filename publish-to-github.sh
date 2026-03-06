#!/bin/bash

# AgentGuard GitHub 发布脚本

set -e

echo "🚀 AgentGuard GitHub 发布脚本"
echo ""

# 检查 gh CLI
if ! command -v gh &> /dev/null; then
    echo "❌ 错误：gh CLI 未安装"
    echo "请安装：https://cli.github.com/"
    exit 1
fi

echo "✅ gh CLI 已安装"

# 检查登录状态
if ! gh auth status &> /dev/null; then
    echo "⚠️  未登录 GitHub，请先运行：gh auth login"
    gh auth login
fi

echo "✅ GitHub 已登录"

# 检查远程仓库
REMOTE_URL=$(git remote get-url origin 2>/dev/null || echo "")

if [[ "$REMOTE_URL" != *"hyperbrain/agent-guard"* ]]; then
    echo "⚠️  远程仓库未设置，创建新仓库..."
    gh repo create hyperbrain/agent-guard --public --push
else
    echo "✅ 远程仓库已配置"
    git push -u origin main
fi

echo ""
echo "📦 创建 Git Tag"
git tag -a v0.1.0-alpha -m "AgentGuard v0.1.0-alpha - Initial release"
git push origin v0.1.0-alpha

echo ""
echo "🎉 创建 GitHub Release"
gh release create v0.1.0-alpha \
    --title "🎉 AgentGuard v0.1.0-alpha" \
    --notes-file RELEASE_NOTES_v0.1.0.md \
    --generate-notes

echo ""
echo "✅ 发布完成！"
echo ""
echo "📊 查看项目：https://github.com/hyperbrain/agent-guard"
echo "📝 查看 Release: https://github.com/hyperbrain/agent-guard/releases/tag/v0.1.0-alpha"
echo ""
echo "💡 下一步:"
echo "   1. 分享到 Twitter/X"
echo "   2. 发布到 Product Hunt"
echo "   3. 提交到 Hacker News"
echo "   4. 撰写博客文章"
