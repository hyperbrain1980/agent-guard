# 🎉 AgentGuard v0.1.0-alpha

**发布日期**: 2026-03-06  
**类型**: Alpha 预览版

---

## 🚀 新功能

### 核心监控引擎
- 🛡️ **操作监控** - 支持装饰器、上下文管理器、直接调用三种方式
- 📊 **风险评分** - 实时评估操作风险（0-100 分，四级分类）
- 🔧 **规则引擎** - 10+ 预定义安全规则，支持自定义规则
- 📝 **日志记录** - SQLite + JSONL 双重存储，支持查询和统计

### Web 界面
- 📱 **实时仪表盘** - 统计卡片、风险分布图、操作趋势图
- 🔔 **告警管理** - 查看、确认、解决告警
- 📊 **数据可视化** - Chart.js 图表，30 秒自动刷新
- 📚 **API 文档** - FastAPI 自动生成的交互式文档

### CLI 工具
- `agent-guard start` - 启动 Web 服务
- `agent-guard init` - 初始化配置文件
- `agent-guard status` - 查看服务状态
- `agent-guard test` - 运行功能测试

### 框架集成
- ✅ **LangChain** - 完整示例代码
- ✅ **通用 Python** - 装饰器和上下文管理器支持
- 🚧 **Qwen-Agent** - 计划中
- 📅 **AutoGen** - 计划中

---

## 📦 快速开始

### 安装

```bash
# 克隆项目
git clone https://github.com/hyperbrain/agent-guard.git
cd agent-guard

# 安装依赖
pip install -r requirements.txt

# 初始化配置
agent-guard init

# 启动服务
agent-guard start
```

### 访问

- **仪表盘**: http://localhost:8000/dashboard
- **API 文档**: http://localhost:8000/docs

---

## 🛡️ 安全规则

### 默认阻止的高风险操作

- ❌ 删除家目录文件
- ❌ 写入 SSH 目录
- ❌ 执行 sudo 命令
- ❌ 执行 `rm -rf` 命令

### 需要确认的中风险操作

- ⚠️ 读取 SSH 私钥文件
- ⚠️ 读取 AWS 配置
- ⚠️ 访问非标准端口
- ⚠️ 调用代码执行工具

---

## 📊 统计

- **代码行数**: ~2500+
- **核心文件**: 10 个
- **API 端点**: 10+
- **安全规则**: 10+
- **文档**: 6 个
- **示例**: 2 个

---

## 🎯 路线图

### v0.2.0（2 周后）
- [ ] 沙箱隔离功能
- [ ] 邮件通知
- [ ] Webhook 通知
- [ ] 改进 Web UI

### v0.3.0（1 个月后）
- [ ] Qwen-Agent 适配器
- [ ] AutoGen 适配器
- [ ] 机器学习异常检测
- [ ] 单元测试覆盖率 80%

### v1.0.0（3 个月后）
- [ ] 生产就绪
- [ ] 完整文档
- [ ] 云服务上线
- [ ] 企业版功能

---

## 🐛 已知问题

- 沙箱隔离功能未实现（预留接口）
- 人工确认流程未实现（默认自动通过）
- 通知渠道只有控制台（邮件/Webhook 待开发）
- 单元测试覆盖率低

详细问题请查看 [Issues](https://github.com/hyperbrain/agent-guard/issues)

---

## 🤝 贡献

欢迎贡献代码、报告问题或提出建议！

```bash
# Fork 项目
git fork https://github.com/hyperbrain/agent-guard

# 创建功能分支
git checkout -b feature/amazing-feature

# 提交更改
git commit -m 'Add amazing feature'

# 推送到分支
git push origin feature/amazing-feature

# 创建 Pull Request
```

---

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

---

## 🙏 致谢

灵感来源：
- [LangChain](https://github.com/langchain-ai/langchain)
- [Cisco AI Defense](https://blogs.cisco.com/news/one-platform-for-the-agentic-ai-era)
- [Lakera Guard](https://www.lakera.ai/)

---

## 📬 联系方式

- **问题反馈**: [GitHub Issues](https://github.com/hyperbrain/agent-guard/issues)
- **项目主页**: https://github.com/hyperbrain/agent-guard
- **文档**: https://github.com/hyperbrain/agent-guard#readme

---

**Full Changelog**: https://github.com/hyperbrain/agent-guard/commits/v0.1.0-alpha
