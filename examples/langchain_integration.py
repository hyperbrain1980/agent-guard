"""
示例 2: LangChain 集成

演示如何在 LangChain Agent 中使用 AgentGuard
"""

from langchain.agents import initialize_agent, Tool
from langchain.llms import FakeListLLM  # 示例用假 LLM
from agent_guard import AgentGuard

# 初始化 AgentGuard
guard = AgentGuard()

# 创建带监控的工具
def search_with_guard(query: str) -> str:
    """带安全监控的搜索工具"""
    # 记录网络请求
    if not guard.log_network_request(
        f"https://search.example.com?q={query}",
        agent_name="langchain-agent"
    ):
        return "搜索被安全策略阻止"
    
    # 实际搜索逻辑
    return f"搜索结果：{query}"

def file_reader_with_guard(path: str) -> str:
    """带安全监控的文件读取工具"""
    # 记录文件读取
    if not guard.log_file_read(path, agent_name="langchain-agent"):
        return f"读取文件 {path} 被安全策略阻止"
    
    # 实际读取逻辑
    return f"文件内容：{path}"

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

# 初始化 Agent（示例用假 LLM）
llm = FakeListLLM(responses=["好的，我来帮你搜索"])
agent = initialize_agent(
    tools,
    llm,
    agent="zero-shot-react-description",
    verbose=True,
)

# 运行 Agent
print("🤖 运行 LangChain Agent")
try:
    result = agent.run("帮我搜索 Python 教程")
    print(f"✅ 结果：{result}")
except Exception as e:
    print(f"⚠️  错误：{e}")

# 获取统计
stats = guard.get_statistics(hours=1)
print(f"\n📊 监控统计:")
print(f"总操作数：{stats['total_operations']}")
print(f"告警数：{stats['total_alerts']}")
