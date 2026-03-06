# 常见问题 (FAQ)

## 安装和配置

### Q: AgentGuard 支持哪些 Python 版本？

A: 支持 Python 3.10、3.11 和 3.12。

### Q: 如何安装 AgentGuard？

A: 有两种方式：

**方式 1: 从源码安装**
```bash
git clone https://github.com/hyperbrain/agent-guard.git
cd agent-guard
pip install -r requirements.txt
```

**方式 2: 从 PyPI 安装**（即将发布）
```bash
pip install agent-guard
```

### Q: 配置文件在哪里？

A: 默认在当前目录的 `config.yaml`。可以使用 `--config` 参数指定：
```bash
agent-guard start --config /path/to/config.yaml
```

### Q: 如何修改监听地址和端口？

A: 在配置文件中修改：
```yaml
agent_guard:
  host: "0.0.0.0"  # 监听所有接口
  port: 9000       # 自定义端口
```

或在启动时指定：
```bash
agent-guard start --host 0.0.0.0 --port 9000
```

---

## 使用问题

### Q: 如何监控我的 Agent？

A: 有三种方式：

**1. 直接调用**
```python
guard.log_file_read("/path", agent_name="my-agent")
```

**2. 装饰器**
```python
@guard.monitor(agent_name="my-agent")
def my_function():
    pass
```

**3. 上下文管理器**
```python
with guard.watch("操作描述", agent_name="my-agent"):
    pass
```

### Q: 为什么我的操作没有被阻止？

A: 可能的原因：
1. 操作风险分数不够高
2. 规则条件不匹配
3. 规则动作设置为 `log` 而非 `block`

检查日志查看规则匹配情况：
```bash
tail -f logs/agent-guard.log | grep "Rule"
```

### Q: 如何添加自定义规则？

A: 在配置文件中添加：
```yaml
agent_guard:
  rules:
    custom_rules:
      - name: "我的规则"
        condition: "type == 'file.delete'"
        action: "block"
        risk_score: 80
```

### Q: 如何禁用某条默认规则？

A: 目前不支持直接禁用，但可以通过自定义规则覆盖：
```yaml
custom_rules:
  - name: "覆盖默认规则"
    condition: "False"  # 永远不匹配
    action: "allow"
```

---

## 告警和日志

### Q: 告警存储在哪里？

A: 默认存储在 `agent_guard.db` SQLite 数据库中，同时 JSONL 格式日志存储在 `logs/` 目录。

### Q: 如何查看历史告警？

A: 通过 Web 仪表盘或 API：
```bash
curl http://localhost:8000/api/alerts
```

### Q: 日志文件太大怎么办？

A: 配置日志轮转：
```yaml
agent_guard:
  logging:
    rotation: "100MB"  # 每个文件最大 100MB
    retention: "7d"    # 保留 7 天
```

### Q: 如何导出审计报告？

A: 通过 API：
```bash
curl http://localhost:8000/api/reports/audit?days=30
```

---

## 集成问题

### Q: 支持哪些 Agent 框架？

A: 目前支持：
- ✅ LangChain（完整支持）
- ✅ 通用 Python 代码
- 🚧 Qwen-Agent（开发中）
- 📅 AutoGen（计划中）

### Q: 如何在 LangChain 中使用？

A: 参考示例代码：
```python
from agent_guard import AgentGuard

guard = AgentGuard()

def safe_search(query):
    guard.log_network_request(f"https://search?q={query}")
    return search(query)
```

### Q: 可以同时监控多个 Agent 吗？

A: 可以！通过 `agent_name` 参数区分：
```python
guard.log_file_read("/path", agent_name="agent-1")
guard.log_file_read("/path", agent_name="agent-2")
```

---

## 性能问题

### Q: AgentGuard 会影响 Agent 性能吗？

A: 影响很小。每次操作评估约增加 1-5ms 延迟。

### Q: 数据库会很大吗？

A: 取决于使用频率。一般每天 1000 次操作约产生 1-2MB 数据。配置日志轮转可以自动清理。

### Q: 可以分布式部署吗？

A: 目前不支持。v2.0 计划支持。

---

## 安全问题

### Q: AgentGuard 本身安全吗？

A: AgentGuard 只记录和操作评估，不执行任何实际操作。数据存储在本地，不会上传。

### Q: 如何保护 AgentGuard 的数据？

A: 建议：
1. 设置数据库文件权限：`chmod 600 agent_guard.db`
2. 使用 HTTPS（生产环境）
3. 定期备份数据库

### Q: 支持认证吗？

A: 目前不支持。v0.2.0 计划添加 Token 认证。

---

## 开发相关

### Q: 如何贡献代码？

A: 
1. Fork 项目
2. 创建功能分支
3. 提交 PR
4. 通过审查后合并

### Q: 如何运行测试？

A:
```bash
pip install pytest pytest-cov
pytest --cov=agent_guard tests/
```

### Q: 代码风格要求？

A: 使用 Black 格式化，Ruff lint：
```bash
black agent_guard/
ruff check agent_guard/
```

---

## 其他

### Q: 有商业支持吗？

A: 目前只有社区支持。企业版计划中。

### Q: 许可证是什么？

A: MIT License，可以自由使用和修改。

### Q: 如何获取帮助？

A: 
- GitHub Issues: https://github.com/hyperbrain/agent-guard/issues
- 邮件：(待添加)

---

**最后更新**: 2026-03-06  
**维护者**: 超脑
