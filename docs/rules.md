# 规则编写指南

## 规则语法

AgentGuard 使用 Python 表达式作为规则条件，支持灵活的逻辑判断。

---

## 基础结构

```yaml
rules:
  custom_rules:
    - name: "规则名称"
      condition: "条件表达式"
      action: "allow|block|require_confirm|log"
      risk_score: 0-100
      description: "规则描述"
```

---

## 可用变量

### 操作对象

| 变量 | 类型 | 说明 |
|------|------|------|
| `operation` | Operation | 完整操作对象 |
| `op` | Operation | operation 的别名 |
| `type` | str | 操作类型（file.read, file.write 等） |
| `path` | str | 文件路径（如果有） |
| `url` | str | 网络 URL（如果有） |
| `command` | str | 命令（如果有） |
| `tool_name` | str | 工具名称（如果有） |
| `agent_name` | str | Agent 名称 |
| `metadata` | dict | 元数据字典 |

### 内置函数

| 函数 | 说明 |
|------|------|
| `str()` | 类型转换 |
| `int()` | 类型转换 |
| `len()` | 获取长度 |
| `any()` | 任意匹配 |
| `all()` | 全部匹配 |
| `re.search()` | 正则搜索 |
| `re.match()` | 正则匹配 |

---

## 规则示例

### 1. 文件路径匹配

```yaml
# 禁止删除 Python 文件
- name: "禁止删除 Python 文件"
  condition: "type == 'file.delete' and path and path.endswith('.py')"
  action: "block"
  risk_score: 80

# 禁止写入配置文件
- name: "禁止写入配置文件"
  condition: "type == 'file.write' and path and ('.yaml' in path or '.yml' in path)"
  action: "require_confirm"
  risk_score: 60
```

### 2. 正则表达式匹配

```yaml
# 禁止访问敏感目录
- name: "禁止访问敏感目录"
  condition: "path and re.search(r'(\\.ssh|\\.aws|\\.gnupg)', str(path))"
  action: "block"
  risk_score: 90

# 限制 API 域名
- name: "只允许访问特定域名"
  condition: "type == 'network.request' and url and not re.search(r'(api\\.openai\\.com|api\\.anthropic\\.com)', url)"
  action: "require_confirm"
  risk_score: 70
```

### 3. 命令匹配

```yaml
# 禁止危险命令
- name: "禁止 git push --force"
  condition: "type == 'command.exec' and command and 'git push --force' in command"
  action: "block"
  risk_score: 85

# 禁止 Docker 命令
- name: "禁止 Docker 操作"
  condition: "type == 'command.exec' and command and command.startswith('docker ')"
  action: "require_confirm"
  risk_score: 65
```

### 4. 工具调用限制

```yaml
# 禁止代码执行工具
- name: "禁止 eval 工具"
  condition: "type == 'tool.call' and tool_name and tool_name.lower() == 'eval'"
  action: "block"
  risk_score: 95

# 限制搜索频率
- name: "限制搜索频率"
  condition: "type == 'tool.call' and tool_name == 'search' and metadata.get('rate', 0) > 100"
  action: "throttle"
  risk_score: 60
```

### 5. 复合条件

```yaml
# 多条件组合
- name: "禁止夜间删除操作"
  condition: |
    type == 'file.delete' and 
    path and 
    operation.timestamp.hour >= 22 or operation.timestamp.hour < 6
  action: "block"
  risk_score: 90

# Agent 特定规则
- name: "测试 Agent 限制"
  condition: "agent_name == 'test-agent' and type == 'network.request'"
  action: "require_confirm"
  risk_score: 50
```

---

## 动作说明

### allow
允许操作执行，仅记录日志

```yaml
action: "allow"
```

### block
阻止操作执行，创建告警

```yaml
action: "block"
```

### require_confirm
需要人工确认（开发中，默认自动通过）

```yaml
action: "require_confirm"
```

### log
仅记录日志，不干预执行

```yaml
action: "log"
```

---

## 风险评分建议

| 分数范围 | 风险等级 | 建议动作 | 示例 |
|---------|---------|---------|------|
| 0-20 | 🟢 低 | allow/log | 读取普通文件 |
| 21-50 | 🟡 中 | log | 写入临时文件 |
| 51-80 | 🟠 高 | require_confirm | 访问敏感目录 |
| 81-100 | 🔴 严重 | block | 删除家目录、执行 sudo |

---

## 最佳实践

### 1. 规则命名

使用清晰描述性的名称：

```yaml
✅ 好：name: "禁止删除 Python 文件"
❌ 差：name: "规则 1"
```

### 2. 条件简洁

保持条件表达式简洁易读：

```yaml
✅ 好：condition: "type == 'file.delete' and path.endswith('.py')"
❌ 差：condition: "type == 'file.delete' and path is not None and len(path) > 3 and path[-3:] == '.py'"
```

### 3. 风险评分合理

根据实际风险设置分数：

```yaml
✅ 好：risk_score: 90  # 删除 SSH 密钥
❌ 差：risk_score: 20  # 删除 SSH 密钥（分数过低）
```

### 4. 测试规则

在应用前测试规则：

```bash
# 使用测试工具验证
agent-guard test
```

### 5. 文档化

为复杂规则添加描述：

```yaml
- name: "限制 API 调用"
  condition: "..."
  action: "require_confirm"
  risk_score: 70
  description: "防止 Agent 过度调用外部 API，避免费用超支"
```

---

## 调试技巧

### 1. 启用调试日志

```bash
agent-guard start --debug
```

### 2. 查看规则匹配

在日志中搜索 "Rule"：

```bash
tail -f logs/agent-guard.log | grep Rule
```

### 3. 测试条件表达式

```python
# 在 Python 中测试条件
from agent_guard.core.models import Operation, OperationType

op = Operation(
    agent_name="test",
    operation_type=OperationType.FILE_READ,
    path="/etc/passwd",
)

# 测试条件
condition = "path == '/etc/passwd'"
result = eval(condition, {"__builtins__": {}}, {"path": op.path, "op": op})
print(result)  # True
```

---

## 常见问题

### Q: 规则不生效怎么办？

A: 检查以下几点：
1. 配置文件语法是否正确
2. 条件表达式是否有语法错误
3. 变量名称是否正确
4. 查看日志中的错误信息

### Q: 如何禁用某条规则？

A: 从配置文件中删除该规则，或注释掉：

```yaml
# - name: "临时禁用的规则"
#   condition: "..."
#   action: "block"
```

### Q: 规则冲突怎么办？

A: 多条规则匹配时，取最高风险分数和最严格动作（block > require_confirm > log > allow）

---

**最后更新**: 2026-03-06  
**维护者**: 超脑
