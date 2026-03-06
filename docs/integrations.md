# 集成示例

## LangChain 集成

### 基础集成

```python
from agent_guard import AgentGuard
from langchain.agents import initialize_agent, Tool
from langchain.llms import OpenAI

# 初始化 AgentGuard
guard = AgentGuard()

# 创建带监控的工具
def search_with_guard(query: str) -> str:
    """带安全监控的搜索工具"""
    # 记录网络请求
    if not guard.log_network_request(
        f"https://api.search.com?q={query}",
        agent_name="langchain-agent"
    ):
        return "搜索被安全策略阻止"
    
    # 实际搜索逻辑
    return f"搜索结果：{query}"

def file_reader_with_guard(path: str) -> str:
    """带安全监控的文件读取工具"""
    # 记录文件读取
    if not guard.log_file_read(path, agent_name="langchain-agent"):
        return f"读取文件 {path} 被阻止"
    
    # 实际读取逻辑
    with open(path, 'r') as f:
        return f.read()

# 定义工具
tools = [
    Tool(
        name="Search",
        func=search_with_guard,
        description="搜索网络信息",
    ),
    Tool(
        name="FileReader",
        func=file_reader_with_guard,
        description="读取文件内容",
    ),
]

# 初始化 Agent
llm = OpenAI(temperature=0)
agent = initialize_agent(
    tools,
    llm,
    agent="zero-shot-react-description",
    verbose=True,
)

# 运行 Agent
result = agent.run("帮我搜索 Python 教程并读取配置文件")
```

### 使用装饰器

```python
from agent_guard import AgentGuard

guard = AgentGuard()

@guard.monitor(agent_name="langchain-agent")
def custom_tool(query: str) -> str:
    """自定义工具，自动监控"""
    # 所有操作都会被记录
    return process(query)
```

---

## Qwen-Agent 集成

### 基础集成

```python
from agent_guard import AgentGuard
from qwen_agent.agents import Assistant

# 初始化 AgentGuard
guard = AgentGuard()

# 创建工具
def my_tool(query: str) -> str:
    # 记录工具调用
    guard.log_tool_call(
        tool_name="my_tool",
        arguments={"query": query},
        agent_name="qwen-agent"
    )
    
    # 实际逻辑
    return f"处理：{query}"

# 注册工具到 Qwen-Agent
tools = {
    "my_tool": {
        "function": my_tool,
        "description": "我的自定义工具"
    }
}

# 创建 Agent
bot = Assistant(
    llm={'model': 'qwen-max'},
    function_list=list(tools.keys()),
)

# 运行
response = bot.run("帮我处理这个查询")
```

---

## AutoGen 集成

### 基础集成

```python
from agent_guard import AgentGuard
from autogen import ConversableAgent

# 初始化 AgentGuard
guard = AgentGuard()

# 创建带监控的 Agent
def guarded_function_call(func_name: str, args: dict):
    # 记录工具调用
    guard.log_tool_call(
        tool_name=func_name,
        arguments=args,
        agent_name="autogen-agent"
    )
    
    # 实际调用
    return call_function(func_name, args)

# 创建 Agent
agent = ConversableAgent(
    name="assistant",
    llm_config={"config_list": [...]},
)

# 注册函数
agent.register_function(
    function_map={
        "search": lambda q: guarded_function_call("search", {"q": q})
    }
)
```

---

## 自定义 Python 代码

### 装饰器方式

```python
from agent_guard import AgentGuard

guard = AgentGuard()

@guard.monitor(agent_name="custom-agent")
def process_data(data):
    """处理数据，自动监控"""
    # 所有操作都会被记录
    result = transform(data)
    save(result)
    return result
```

### 上下文管理器

```python
from agent_guard import AgentGuard

guard = AgentGuard()

def sensitive_operation():
    """敏感操作，使用上下文管理器"""
    with guard.watch("数据处理", agent_name="custom-agent"):
        # 这个代码块会被监控
        process_sensitive_data()
```

### 手动记录

```python
from agent_guard import AgentGuard

guard = AgentGuard()

def my_function():
    # 记录文件操作
    guard.log_file_read("/path/to/file", agent_name="custom-agent")
    
    # 记录网络请求
    guard.log_network_request(
        "https://api.example.com",
        method="POST",
        agent_name="custom-agent"
    )
    
    # 记录工具调用
    guard.log_tool_call(
        tool_name="calculator",
        arguments={"expression": "2+2"},
        agent_name="custom-agent"
    )
```

---

## 多 Agent 监控

### 场景：多个 Agent 同时运行

```python
from agent_guard import AgentGuard

guard = AgentGuard()

# Agent 1
@guard.monitor(agent_name="research-agent")
def research_task():
    guard.log_network_request("https://arxiv.org")
    return "研究结果"

# Agent 2
@guard.monitor(agent_name="writing-agent")
def writing_task():
    guard.log_file_write("output.md")
    return "文章"

# Agent 3
@guard.monitor(agent_name="review-agent")
def review_task():
    guard.log_file_read("output.md")
    return "评审意见"

# 同时运行多个 Agent
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor() as executor:
    futures = [
        executor.submit(research_task),
        executor.submit(writing_task),
        executor.submit(review_task),
    ]
    
    results = [f.result() for f in futures]

# 查看每个 Agent 的统计
stats = guard.get_statistics(hours=1)
print(f"总操作数：{stats['total_operations']}")

# 按 Agent 名称筛选
ops = guard.logger.get_operations(agent_name="research-agent", limit=10)
```

---

## 框架对比

| 框架 | 集成难度 | 支持程度 | 示例 |
|------|---------|---------|------|
| **LangChain** | ⭐⭐⭐⭐⭐ | ✅ 完整 | 上方示例 |
| **Qwen-Agent** | ⭐⭐⭐⭐ | ✅ 良好 | 上方示例 |
| **AutoGen** | ⭐⭐⭐⭐ | ✅ 良好 | 上方示例 |
| **Custom Python** | ⭐⭐⭐⭐⭐ | ✅ 完整 | 上方示例 |

---

## 最佳实践

### 1. 统一 Agent 命名

```python
# ✅ 好：使用一致的命名
guard.log_file_read("/path", agent_name="research-agent-v1")

# ❌ 差：命名混乱
guard.log_file_read("/path", agent_name="agent1")
guard.log_file_read("/path", agent_name="test")
```

### 2. 记录详细元数据

```python
# ✅ 好：包含完整信息
guard.log_network_request(
    url="https://api.example.com",
    method="POST",
    agent_name="my-agent",
    # 额外元数据
    metadata={
        "request_id": "123",
        "payload_size": 1024,
        "timeout": 30,
    }
)
```

### 3. 批量操作监控

```python
# ✅ 好：批量记录
def batch_process(items):
    with guard.watch("批量处理", agent_name="processor"):
        for item in items:
            process(item)
```

### 4. 错误处理

```python
# ✅ 好：包含错误信息
try:
    result = dangerous_operation()
except Exception as e:
    guard.log_tool_call(
        tool_name="dangerous_op",
        metadata={"error": str(e)},
        agent_name="my-agent"
    )
    raise
```

---

## 常见问题

### Q: 如何在现有 Agent 中添加监控？

A: 最简单的方式是使用装饰器：
```python
from agent_guard import AgentGuard
guard = AgentGuard()

@guard.monitor
def existing_function():
    pass
```

### Q: 监控会影响性能吗？

A: 影响很小，每次操作约增加 1-5ms 延迟。

### Q: 如何区分不同 Agent 的操作？

A: 使用 `agent_name` 参数：
```python
guard.log_file_read("/path", agent_name="agent-1")
guard.log_file_read("/path", agent_name="agent-2")
```

### Q: 可以动态启用/禁用监控吗？

A: 可以，通过条件判断：
```python
def maybe_monitored_operation(enable_monitoring=True):
    if enable_monitoring:
        with guard.watch("操作"):
            do_something()
    else:
        do_something()
```

---

**最后更新**: 2026-03-06  
**维护者**: 超脑
