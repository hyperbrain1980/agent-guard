# API 文档

## REST API

### 基础信息

- **Base URL**: `http://localhost:8000/api`
- **认证**: 暂无（开发中）
- **返回格式**: JSON

---

### 端点列表

#### 1. 获取统计信息

```http
GET /api/statistics
```

**参数**:
- `hours` (int, optional): 统计时间范围（小时），默认 24

**响应示例**:
```json
{
  "total_operations": 150,
  "blocked_operations": 5,
  "total_alerts": 12,
  "risk_distribution": {
    "low": 120,
    "medium": 20,
    "high": 8,
    "critical": 2
  }
}
```

---

#### 2. 获取操作记录

```http
GET /api/operations
```

**参数**:
- `hours` (int, optional): 时间范围（小时），默认 24
- `agent_name` (str, optional): Agent 名称过滤
- `risk_level` (str, optional): 风险等级过滤（low/medium/high/critical）
- `limit` (int, optional): 返回数量限制，默认 100

**响应示例**:
```json
[
  {
    "id": "20260306220000000001",
    "timestamp": "2026-03-06T22:00:00",
    "operation_type": "file.read",
    "agent_name": "test-agent",
    "description": "读取文件",
    "risk_level": "low",
    "status": "allowed"
  }
]
```

---

#### 3. 获取告警记录

```http
GET /api/alerts
```

**参数**:
- `status` (str, optional): 告警状态（new/acknowledged/resolved）
- `risk_level` (str, optional): 风险等级过滤
- `limit` (int, optional): 返回数量限制，默认 100

**响应示例**:
```json
[
  {
    "id": "20260306220000000001",
    "timestamp": "2026-03-06T22:00:00",
    "operation_id": "op123",
    "risk_level": "high",
    "message": "检测到高风险操作",
    "status": "new"
  }
]
```

---

#### 4. 确认告警

```http
POST /api/alerts/{alert_id}/acknowledge
```

**参数**:
- `alert_id` (str, path): 告警 ID
- `handled_by` (str, body, optional): 处理人

**响应示例**:
```json
{
  "status": "success",
  "alert_id": "20260306220000000001"
}
```

---

#### 5. 解决告警

```http
POST /api/alerts/{alert_id}/resolve
```

**参数**:
- `alert_id` (str, path): 告警 ID
- `handled_by` (str, body, optional): 处理人

**响应示例**:
```json
{
  "status": "success",
  "alert_id": "20260306220000000001"
}
```

---

#### 6. 生成审计报告

```http
GET /api/reports/audit
```

**参数**:
- `days` (int, optional): 报告天数，默认 7

**响应示例**:
```json
{
  "id": "report_001",
  "start_time": "2026-03-01T00:00:00",
  "end_time": "2026-03-07T23:59:59",
  "total_operations": 1000,
  "blocked_operations": 25,
  "alerts_generated": 50,
  "risk_distribution": {
    "low": 800,
    "medium": 150,
    "high": 40,
    "critical": 10
  },
  "recommendations": [
    "检测到 40 次高风险操作，建议审查相关 Agent 的权限配置"
  ]
}
```

---

## Python API

### 初始化

```python
from agent_guard import AgentGuard

# 基础初始化
guard = AgentGuard()

# 自定义配置
guard = AgentGuard(
    db_path="./my_agent_guard.db",
    log_path="./my_logs",
)
```

### 记录操作

```python
# 文件读取
guard.log_file_read("/path/to/file", agent_name="my-agent")

# 文件写入
guard.log_file_write("/path/to/file", agent_name="my-agent")

# 网络请求
guard.log_network_request(
    "https://api.example.com",
    method="POST",
    agent_name="my-agent"
)

# 工具调用
guard.log_tool_call(
    tool_name="search",
    arguments={"query": "hello"},
    agent_name="my-agent"
)
```

### 装饰器

```python
@guard.monitor(agent_name="my-agent")
def my_agent_function():
    # 自动监控
    return result
```

### 上下文管理器

```python
with guard.watch("敏感操作", agent_name="my-agent"):
    # 监控代码块
    do_something()
```

### 查询统计

```python
# 获取统计信息
stats = guard.get_statistics(hours=24)
print(f"总操作数：{stats['total_operations']}")
print(f"被阻止操作：{stats['blocked_operations']}")

# 获取最近告警
alerts = guard.get_recent_alerts(limit=50)
for alert in alerts:
    print(f"{alert.risk_level}: {alert.message}")
```

---

## Web 界面

### 访问地址

- **仪表盘**: http://localhost:8000/dashboard
- **API 文档**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 仪表盘功能

1. **统计卡片**
   - 总操作数
   - 被阻止操作
   - 总告警数
   - 安全评分

2. **图表**
   - 风险分布饼图
   - 操作趋势图

3. **告警管理**
   - 查看告警
   - 确认告警
   - 解决告警

4. **操作日志**
   - 查看所有操作
   - 筛选和搜索

---

## CLI 命令

### 启动服务

```bash
agent-guard start
agent-guard start --host 0.0.0.0 --port 8000
agent-guard start --config config.yaml --debug
```

### 初始化配置

```bash
agent-guard init
agent-guard init --config my_config.yaml
```

### 查看状态

```bash
agent-guard status
```

### 运行测试

```bash
agent-guard test
```

---

**最后更新**: 2026-03-06  
**维护者**: 超脑
