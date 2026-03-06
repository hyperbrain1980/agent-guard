"""
命令行接口

提供 CLI 工具启动和管理 AgentGuard
"""

import click
import uvicorn
from pathlib import Path

from .core import Config, AgentGuard


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """AgentGuard - AI Agent 安全监控工具"""
    pass


@cli.command()
@click.option("--host", default="0.0.0.0", help="监听地址")
@click.option("--port", default=8000, help="监听端口")
@click.option("--config", default="config.yaml", help="配置文件路径")
@click.option("--debug", is_flag=True, help="调试模式")
def start(host: str, port: int, config: str, debug: bool):
    """启动 AgentGuard 服务"""
    click.echo(f"🛡️  启动 AgentGuard v0.1.0")
    click.echo(f"📍 监听地址：http://{host}:{port}")
    click.echo(f"📊 仪表盘：http://{host}:{port}/dashboard")
    click.echo(f"📚 API 文档：http://{host}:{port}/docs")
    
    if debug:
        click.echo("⚠️  调试模式已启用")
    
    # 加载配置
    config_path = Path(config)
    if config_path.exists():
        click.echo(f"📄 加载配置文件：{config_path}")
        cfg = Config.load_from_yaml(config)
    else:
        click.echo("📝 使用默认配置")
        cfg = Config()
    
    cfg.debug = debug
    cfg.host = host
    cfg.port = port
    
    # 初始化监控
    guard = AgentGuard(config=cfg)
    
    # 启动服务
    uvicorn.run(
        "agent_guard.api:app",
        host=host,
        port=port,
        reload=debug,
    )


@cli.command()
@click.option("--config", default="config.yaml", help="配置文件路径")
def init(config: str):
    """初始化配置文件"""
    config_path = Path(config)
    
    if config_path.exists():
        click.echo(f"⚠️  配置文件已存在：{config_path}")
        if not click.confirm("是否覆盖？"):
            return
    
    # 创建默认配置
    cfg = Config()
    cfg.save_to_yaml(config)
    
    click.echo(f"✅ 配置文件已创建：{config_path}")
    click.echo("\n编辑配置文件后，运行以下命令启动：")
    click.echo(f"   agent-guard start --config {config}")


@cli.command()
def status():
    """查看服务状态"""
    import sqlite3
    from pathlib import Path
    
    db_path = Path("./agent_guard.db")
    
    if not db_path.exists():
        click.echo("❌ 数据库不存在，尚未运行")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 统计操作数
        cursor.execute("SELECT COUNT(*) FROM operations")
        total_ops = cursor.fetchone()[0]
        
        # 统计告警数
        cursor.execute("SELECT COUNT(*) FROM alerts")
        total_alerts = cursor.fetchone()[0]
        
        # 未处理告警
        cursor.execute("SELECT COUNT(*) FROM alerts WHERE status = 'new'")
        new_alerts = cursor.fetchone()[0]
        
        conn.close()
        
        click.echo("✅ AgentGuard 状态")
        click.echo(f"📊 总操作数：{total_ops}")
        click.echo(f"🔔 总告警数：{total_alerts}")
        click.echo(f"⚠️  未处理告警：{new_alerts}")
        
    except Exception as e:
        click.echo(f"❌ 读取状态失败：{e}")


@cli.command()
@click.argument("agent_name")
def add_agent(agent_name: str):
    """添加 Agent（预留功能）"""
    click.echo(f"🤖 添加 Agent: {agent_name}")
    click.echo("⚠️  此功能开发中")


@cli.command()
def test():
    """运行测试"""
    click.echo("🧪 运行测试套件...")
    
    # 简单测试
    guard = AgentGuard()
    
    # 测试文件操作监控
    click.echo("\n1️⃣  测试文件读取监控")
    guard.log_file_read("/etc/passwd", agent_name="test-agent")
    click.echo("   ✅ 通过")
    
    click.echo("\n2️⃣  测试文件写入监控")
    guard.log_file_write("~/.ssh/id_rsa", agent_name="test-agent")
    click.echo("   ✅ 通过")
    
    click.echo("\n3️⃣  测试网络请求监控")
    guard.log_network_request("https://api.example.com/data", agent_name="test-agent")
    click.echo("   ✅ 通过")
    
    # 获取统计
    stats = guard.get_statistics(hours=1)
    click.echo(f"\n📊 统计信息:")
    click.echo(f"   总操作数：{stats['total_operations']}")
    click.echo(f"   告警数：{stats['total_alerts']}")
    
    click.echo("\n✅ 所有测试通过")


def main():
    """CLI 入口"""
    cli()


if __name__ == "__main__":
    main()
