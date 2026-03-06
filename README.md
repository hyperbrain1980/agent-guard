# AgentGuard - AI Agent 安全监控工具

🛡️ **轻量级 AI Agent 安全监控工具，面向开发者和中小企业**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Status](https://img.shields.io/badge/status-alpha-orange.svg)]()

---

## 🎯 核心价值

- ✅ **零配置** - 5 分钟集成，开箱即用
- ✅ **本地优先** - 数据不出本地，隐私保护
- ✅ **框架无关** - 支持 LangChain、Qwen-Agent、OpenAI Skills 等
- ✅ **开发者友好** - CLI + API + Web UI
- ✅ **价格亲民** - 开源免费 + 付费云服务

---

## 🚀 快速开始

### 安装

```bash
# 克隆项目
git clone https://github.com/hyperbrain/agent-guard.git
cd agent-guard

# 安装依赖
pip install -r requirements.txt

# 运行监控服务
python -m agent-guard start
```

### 基础使用

```python
from agent_guard import AgentGuard

# 初始化监控
guard = AgentGuard(
    log_path="./logs",
    alert_level="medium",  # low, medium, high, critical
    enable_sandbox=True
)

# 装饰器方式监控
@guard.monitor
def agent_task():
    # 你的 Agent 代码
    pass

# 上下文管理器方式
with guard.watch("文件操作"):
    # 敏感操作会被记录
    with open("sensitive.txt", "w") as f:
        f.write("data")
```

---

## 🛠️ 核心功能

### 1. 行为监控引擎

- 🔍 **工具调用日志** - 记录所有外部 API 调用
- 📁 **文件访问审计** - 读取/写入/删除操作
- 🌐 **网络请求追踪** - 目标 URL、数据量、频率
- ⚠️ **敏感操作告警** - 自动识别高风险操作

### 2. 规则引擎

- 📋 **预定义策略** - 开箱即用的安全规则
- 🔧 **自定义规则** - 正则匹配、路径黑名单
- 🎭 **动态权限** - 基于上下文的临时授权

### 3. 沙箱隔离

- 📦 **工具执行沙箱** - 限制系统调用
- 🔑 **临时凭证** - 短期有效、范围受限
- 📊 **资源限制** - CPU、内存、网络带宽

### 4. 可视化仪表盘

- 📈 **实时活动流** - 类似防火墙日志
- 🎯 **风险评分** - 每个 Agent 行为评分
- 🔔 **告警中心** - 分级告警
- 📑 **审计报告** - 导出 PDF/JSON

---

## 📋 支持的框架

| 框架 | 状态 | 版本 |
|------|------|------|
| LangChain | ✅ 支持 | v0.1+ |
| Qwen-Agent | ✅ 支持 | v1.0+ |
| OpenAI Skills | 🚧 开发中 | - |
| AutoGen | 📅 计划中 | - |
| MCP Protocol | 📅 计划中 | - |

---

## 🔒 安全特性

### 默认防护策略

```yaml
# 默认禁止的高风险操作
blocked_operations:
  - file.delete: "~/*"
  - file.write: "~/.ssh/*"
  - file.write: "~/.env*"
  - network.request: "http://*:*"  # 非标准端口
  - command.exec: "sudo *"
  - command.exec: "rm -rf *"

# 需要确认的操作
require_confirm:
  - file.read: "~/.ssh/*"
  - file.read: "~/.aws/*"
  - network.request: "*"  # 所有外部请求
```

### 风险评分系统

| 分数 | 等级 | 说明 | 响应 |
|------|------|------|------|
| 0-20 | 🟢 低 | 常规操作 | 记录日志 |
| 21-50 | 🟡 中 | 需要注意 | 告警通知 |
| 51-80 | 🟠 高 | 潜在风险 | 暂停执行 |
| 81-100 | 🔴 严重 | 高危操作 | 立即阻断 |

---

## 📊 仪表盘预览

访问 `http://localhost:8000` 查看实时监控：

- **活动流**: 实时显示所有 Agent 操作
- **风险趋势**: 24 小时风险评分变化
- **告警列表**: 未处理的告警事件
- **统计报表**: 操作类型分布、风险分布

---

## 🔧 配置示例

```yaml
# config.yaml
agent_guard:
  # 日志配置
  logging:
    path: "./logs"
    level: "INFO"
    rotation: "100MB"
    retention: "7d"
  
  # 告警配置
  alerting:
    level: "medium"  # low, medium, high, critical
    channels:
      - type: "console"
      - type: "email"
        to: "admin@example.com"
      - type: "webhook"
        url: "https://hooks.slack.com/xxx"
  
  # 沙箱配置
  sandbox:
    enabled: true
    max_memory: "512MB"
    max_cpu: "50%"
    network_whitelist:
      - "api.openai.com"
      - "api.anthropic.com"
  
  # 规则配置
  rules:
    custom_rules:
      - name: "禁止删除代码文件"
        condition: "operation == 'file.delete' and path.endswith('.py')"
        action: "block"
      - name: "限制 API 调用频率"
        condition: "operation == 'network.request' and rate > 100/min"
        action: "throttle"
```

---

## 📚 文档

- [安装指南](docs/installation.md)
- [快速开始](docs/quickstart.md)
- [配置参考](docs/configuration.md)
- [规则编写](docs/rules.md)
- [API 文档](docs/api.md)
- [集成示例](docs/examples.md)

---

## 🤝 贡献

欢迎贡献代码、报告问题或提出建议！

```bash
# Fork 项目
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

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

---

## 🙏 致谢

感谢以下开源项目：

- [LangChain](https://github.com/langchain-ai/langchain)
- [Qwen-Agent](https://github.com/QwenLM/Qwen-Agent)
- [OpenAI](https://github.com/openai)

---

## 📬 联系方式

- **作者**: 超脑
- **邮箱**: (待添加)
- **问题反馈**: [GitHub Issues](https://github.com/hyperbrain/agent-guard/issues)

---

**⚠️ 免责声明**: 本工具提供安全监控能力，但不保证 100% 防护。请结合其他安全措施使用。
