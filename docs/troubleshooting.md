# 故障排查指南

## 服务无法启动

### 问题：端口被占用

**错误信息**:
```
OSError: [Errno 98] Address already in use
```

**解决方案**:
```bash
# 1. 查找占用端口的进程
lsof -i :8000

# 2. 杀死进程
kill -9 <PID>

# 3. 或使用不同端口
agent-guard start --port 9000
```

### 问题：配置文件错误

**错误信息**:
```
yaml.scanner.ScannerError: while scanning a simple key
```

**解决方案**:
```bash
# 检查 YAML 语法
python3 -c "import yaml; yaml.safe_load(open('config.yaml'))"

# 或使用默认配置启动
agent-guard start --debug
```

### 问题：依赖缺失

**错误信息**:
```
ModuleNotFoundError: No module named 'fastapi'
```

**解决方案**:
```bash
# 重新安装依赖
pip install -r requirements.txt

# 或安装缺失的包
pip install fastapi
```

---

## 规则不生效

### 问题：规则条件错误

**症状**: 规则从未匹配

**排查步骤**:
```bash
# 1. 启用调试日志
agent-guard start --debug

# 2. 查看规则评估日志
tail -f logs/agent-guard.log | grep "Rule"

# 3. 检查错误信息
# 查找 "Rule evaluation failed"
```

**常见问题**:
```yaml
# ❌ 错误：变量名拼写错误
condition: "typ == 'file.read'"  # typ 应该是 type

# ✅ 正确
condition: "type == 'file.read'"
```

### 问题：规则优先级

**症状**: 多条规则冲突

**解决方案**:
- 规则匹配时取最高风险分数
- 动作优先级：block > require_confirm > log > allow

```yaml
# 明确规则优先级
custom_rules:
  - name: "高优先级规则"
    condition: "..."
    action: "block"
    risk_score: 95  # 高分
```

---

## 数据库问题

### 问题：数据库锁定

**错误信息**:
```
sqlite3.OperationalError: database is locked
```

**解决方案**:
```bash
# 1. 停止服务
pkill -f agent-guard

# 2. 删除锁文件
rm agent_guard.db-shm agent_guard.db-wal

# 3. 重启服务
agent-guard start
```

### 问题：数据库损坏

**症状**: 查询失败或数据丢失

**解决方案**:
```bash
# 1. 备份数据
cp agent_guard.db agent_guard.db.backup

# 2. 重建数据库
rm agent_guard.db
agent-guard start

# 3. 从日志恢复（可选）
# JSONL 日志在 logs/ 目录
```

---

## Web 界面问题

### 问题：仪表盘无法访问

**症状**: 浏览器显示无法连接

**排查步骤**:
```bash
# 1. 检查服务是否运行
curl http://localhost:8000/api

# 2. 检查防火墙
sudo ufw status

# 3. 检查监听地址
netstat -tlnp | grep 8000
```

### 问题：图表不显示

**症状**: 仪表盘空白或图表缺失

**解决方案**:
```bash
# 1. 清除浏览器缓存
# Ctrl+Shift+Delete

# 2. 检查浏览器控制台错误
# F12 -> Console

# 3. 确保 Chart.js 可访问
# 检查网络连接
```

---

## 性能问题

### 问题：响应慢

**症状**: 操作评估超过 100ms

**排查步骤**:
```bash
# 1. 检查数据库大小
du -h agent_guard.db

# 2. 查看慢查询
# 在日志中搜索 "took"

# 3. 优化配置
# 减少日志保留时间
# 增加数据库连接池
```

**优化建议**:
```yaml
agent_guard:
  logging:
    retention: "3d"  # 减少保留时间
  db_path: "./agent_guard.db"
  # 使用 SSD 存储
```

### 问题：内存占用高

**症状**: 服务占用超过 500MB 内存

**解决方案**:
```bash
# 1. 限制日志级别
# config.yaml
logging:
  level: "WARNING"  # 减少日志

# 2. 重启服务
pkill -f agent-guard
agent-guard start

# 3. 检查内存泄漏
# 使用 memory_profiler
```

---

## 集成问题

### 问题：LangChain 工具不监控

**症状**: LangChain Agent 的操作未被记录

**解决方案**:
```python
# 确保在工具函数中调用 guard
def my_tool(query):
    guard.log_tool_call("my_tool", {"query": query})
    return process(query)

# 或使用装饰器
@guard.monitor
def my_tool(query):
    return process(query)
```

### 问题：装饰器不工作

**症状**: @guard.monitor 没有效果

**排查步骤**:
```python
# 1. 确保正确导入
from agent_guard import AgentGuard
guard = AgentGuard()

# 2. 确保装饰器语法正确
@guard.monitor(agent_name="test")
def my_function():
    pass

# 3. 检查函数调用
my_function()  # 必须调用函数
```

---

## 日志问题

### 问题：日志文件太大

**症状**: logs/ 目录占用过多磁盘空间

**解决方案**:
```yaml
# 配置日志轮转
agent_guard:
  logging:
    rotation: "50MB"   # 每个文件最大 50MB
    retention: "3d"    # 保留 3 天
```

**手动清理**:
```bash
# 删除旧日志
find logs/ -name "*.jsonl" -mtime +7 -delete

# 压缩旧日志
gzip logs/*.jsonl
```

### 问题：日志不写入

**症状**: logs/ 目录为空

**排查步骤**:
```bash
# 1. 检查目录权限
ls -la logs/

# 2. 修复权限
chmod 755 logs/

# 3. 检查日志级别
# config.yaml
logging:
  level: "INFO"  # 确保不是 CRITICAL
```

---

## 常见问题快速解决

| 问题 | 快速解决 |
|------|---------|
| 服务无法启动 | `pkill -f agent-guard && agent-guard start` |
| 规则不生效 | 检查条件语法，启用调试日志 |
| 数据库锁定 | 删除 `.db-shm` 和 `.db-wal` 文件 |
| 仪表盘空白 | 清除浏览器缓存，检查网络 |
| 内存占用高 | 重启服务，减少日志级别 |
| 日志太多 | 配置 rotation 和 retention |

---

## 获取帮助

### 收集诊断信息

```bash
# 1. 系统信息
uname -a
python3 --version

# 2. 服务状态
ps aux | grep agent-guard

# 3. 日志
tail -100 logs/agent-guard.log

# 4. 配置
cat config.yaml

# 5. 依赖
pip list | grep -E "fastapi|pydantic|uvicorn"
```

### 提交 Issue

在 GitHub 提交 Issue 时包含：
1. 问题描述
2. 错误信息（完整堆栈）
3. 环境信息（OS, Python 版本）
4. 复现步骤
5. 已尝试的解决方案

---

**最后更新**: 2026-03-06  
**维护者**: 超脑
