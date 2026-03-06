"""
示例 1: 基础使用

演示 AgentGuard 的基本用法
"""

from agent_guard import AgentGuard

# 初始化监控
guard = AgentGuard(
    db_path="./agent_guard.db",
    log_path="./logs",
)

print("🛡️ AgentGuard 已初始化")

# 示例 1: 监控文件读取
print("\n📁 测试文件读取监控")
guard.log_file_read("/etc/passwd", agent_name="demo-agent")
print("✅ 已记录：读取 /etc/passwd")

# 示例 2: 监控文件写入（高风险）
print("\n✍️  测试文件写入监控")
guard.log_file_write("~/.ssh/id_rsa", agent_name="demo-agent")
print("✅ 已记录：写入 ~/.ssh/id_rsa（触发告警）")

# 示例 3: 监控网络请求
print("\n🌐 测试网络请求监控")
guard.log_network_request(
    "https://api.openai.com/v1/chat/completions",
    method="POST",
    agent_name="demo-agent"
)
print("✅ 已记录：POST 请求到 api.openai.com")

# 示例 4: 监控工具调用
print("\n🔧 测试工具调用监控")
guard.log_tool_call(
    tool_name="python_interpreter",
    arguments={"code": "print('hello')"},
    agent_name="demo-agent"
)
print("✅ 已记录：调用 python_interpreter")

# 示例 5: 使用装饰器
print("\n🎯 测试装饰器监控")

@guard.monitor(agent_name="demo-agent")
def dangerous_operation():
    """模拟危险操作"""
    print("执行危险操作...")
    return "done"

try:
    result = dangerous_operation()
    print(f"✅ 操作完成：{result}")
except PermissionError as e:
    print(f"⚠️  操作被阻止：{e}")

# 示例 6: 使用上下文管理器
print("\n📦 测试上下文管理器监控")
try:
    with guard.watch("敏感文件操作", agent_name="demo-agent"):
        print("执行敏感操作...")
except PermissionError as e:
    print(f"⚠️  操作被阻止：{e}")

# 获取统计信息
print("\n📊 统计信息")
stats = guard.get_statistics(hours=1)
print(f"总操作数：{stats['total_operations']}")
print(f"被阻止操作：{stats['blocked_operations']}")
print(f"总告警数：{stats['total_alerts']}")
print(f"风险分布：{stats['risk_distribution']}")

print("\n✅ 示例完成！")
print("\n💡 提示:")
print("   - 查看日志：ls -la logs/")
print("   - 查看数据库：sqlite3 agent_guard.db")
print("   - 启动 Web UI: agent-guard start")
