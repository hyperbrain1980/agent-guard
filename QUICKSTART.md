# AgentGuard 快速开始指南

## 🚀 5 分钟快速开始

### 1. 安装

```bash
# 克隆项目
cd ~/clawd/projects/agent-guard

# 安装依赖
pip install -r requirements.txt
```

### 2. 初始化

```bash
# 创建默认配置
agent-guard init
```

### 3. 测试

```bash
# 运行测试
agent-guard test
```

### 4. 启动服务

```bash
# 启动 Web 服务
agent-guard start
```

访问：
- **仪表盘**: http://localhost:8000/dashboard
- **API 文档**: http://localhost:8000/docs

---

## 📖 基础使用

### 方式 1: 直接调用

```python
from agent_guard import AgentGuard

guard = AgentGuard()

# 记录文件操作
guard.log_file_read("/path/to/file", agent_name="my-agent")
guard.log_file_write("/path/to/file", agent_name="my-agent")

# 记录网络请求
guard.log_network_request("https://api.example.com", agent_name="my-agent")

# 记录工具调用
guard.log_tool_call("search", {"query": "hello"}, agent_name="my-agent")
```

### 方式 2: 装饰器

```python
from agent_guard import AgentGuard

guard = AgentGuard()

@guard.monitor(agent_name="my-agent")
def my_agent_function():
    # 这个函数会被自动监控
    return "result"

# 调用
result = my_agent_function()
```

### 方式 3: 上下文管理器

```python
from agent_guard import AgentGuard

guard = AgentGuard()

with guard.watch("敏感操作", agent_name="my-agent"):
    # 这个代码块会被监控
    do_something()
```

---

## 🔧 配置说明

### 默认配置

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
    level: "medium"
    channels:
      - type: "console"
  
  # 沙箱配置
  sandbox:
    enabled: true
    max_memory: "512MB"
    max_cpu: "50%"
  
  # 服务器配置
  host: "0.0.0.0"
  port: 8000
  debug: false
```

### 自定义规则

```yaml
agent_guard:
  rules:
    custom_rules:
      - name: "禁止删除代码文件"
        condition: "operation == 'file.delete' and path.endswith('.py')"
        action: "block"
        risk_score: 80
      
      - name: "限制 API 调用频率"
        condition: "operation == 'network.request' and rate > 100/min"
        action: "throttle"
        risk_score: 60
```

---

## 📊 仪表盘功能

### 实时监控
- 总操作数
- 被阻止操作
- 告警统计
- 安全评分

### 风险分布
- 饼图展示各风险等级分布
- 自动刷新（30 秒）

### 告警管理
- 查看最近告警
- 确认告警
- 解决告警
- 标记误报

### 操作日志
- 查看所有操作记录
- 按 Agent 筛选
- 按风险等级筛选
- 按时间范围筛选

---

## 🔌 框架集成

### LangChain

```python
from agent_guard import AgentGuard
from langchain.agents import initialize_agent, Tool

guard = AgentGuard()

def safe_search(query: str) -> str:
    guard.log_network_request(f"https://search?q={query}")
    return search(query)

tools = [
    Tool(name="Search", func=safe_search, description="安全搜索")
]

agent = initialize_agent(tools, llm)
```

### Qwen-Agent

```python
from agent_guard import AgentGuard

guard = AgentGuard()

# 在 Qwen-Agent 的工具调用处添加监控
@guard.monitor(agent_name="qwen-agent")
def call_tool(tool_name, args):
    return tool.execute(args)
```

---

## 🛡️ 安全策略

### 默认阻止的操作

- ❌ 删除家目录文件 (`rm -rf ~/*`)
- ❌ 写入 SSH 目录 (`~/.ssh/*`)
- ❌ 写入环境变量文件 (`.env*`)
- ❌ 执行 sudo 命令
- ❌ 执行 `rm -rf` 命令

### 需要确认的操作

- ⚠️ 读取 SSH 私钥 (`id_rsa`, `id_ed25519`)
- ⚠️ 读取 AWS 配置 (`.aws/*`)
- ⚠️ 访问非标准端口
- ⚠️ 调用代码执行工具 (`eval`, `exec`)

---

## 📈 监控指标

### 操作类型
- `file.read` - 文件读取
- `file.write` - 文件写入
- `file.delete` - 文件删除
- `network.request` - 网络请求
- `command.exec` - 命令执行
- `tool.call` - 工具调用

### 风险等级
- 🟢 **LOW** (0-20) - 常规操作
- 🟡 **MEDIUM** (21-50) - 需要注意
- 🟠 **HIGH** (51-80) - 潜在风险
- 🔴 **CRITICAL** (81-100) - 高危操作

---

## 🐛 故障排查

### 服务无法启动

```bash
# 检查端口占用
lsof -i :8000

# 查看日志
tail -f logs/agent-guard.log
```

### 数据库错误

```bash
# 删除旧数据库
rm agent_guard.db

# 重启服务
agent-guard start
```

### 规则不生效

```bash
# 检查配置文件
cat config.yaml

# 测试规则
agent-guard test
```

---

## 📚 更多资源

- [完整 API 文档](docs/api.md)
- [规则编写指南](docs/rules.md)
- [集成示例](examples/)
- [常见问题](docs/faq.md)

---

## 💬 获取帮助

遇到问题？
- 查看 [GitHub Issues](https://github.com/hyperbrain/agent-guard/issues)
- 发送邮件至 (待添加)
- 加入讨论群 (待添加)
