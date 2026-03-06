"""
测试 AgentGuard 主监控器
"""

import pytest
import tempfile
import os
from pathlib import Path

from agent_guard import AgentGuard
from agent_guard.core.models import OperationType, RiskLevel


class TestAgentGuard:
    """测试 AgentGuard 主类"""
    
    @pytest.fixture
    def guard(self):
        """创建测试用的 guard 实例"""
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = os.path.join(temp_dir, "test.db")
            log_path = os.path.join(temp_dir, "logs")
            
            guard = AgentGuard(db_path=db_path, log_path=log_path)
            yield guard
    
    def test_initialization(self, guard):
        """测试初始化"""
        assert guard.db_path.endswith("test.db")
        assert guard.log_path.endswith("logs")
        assert guard.logger is not None
        assert guard.rule_engine is not None
    
    def test_log_file_read(self, guard):
        """测试记录文件读取"""
        result = guard.log_file_read("/etc/passwd", agent_name="test-agent")
        
        assert result is True
        
        # 检查统计
        stats = guard.get_statistics(hours=1)
        assert stats["total_operations"] >= 1
    
    def test_log_file_write_high_risk(self, guard):
        """测试记录高风险文件写入"""
        result = guard.log_file_write("~/.ssh/id_rsa", agent_name="test-agent")
        
        # SSH 文件写入应该被阻止
        assert result is False
        
        # 检查告警
        alerts = guard.get_recent_alerts(limit=10)
        assert len(alerts) > 0
        assert any(a.risk_level in ["high", "critical"] for a in alerts)
    
    def test_log_network_request(self, guard):
        """测试记录网络请求"""
        result = guard.log_network_request(
            "https://api.openai.com/v1/chat",
            method="POST",
            agent_name="test-agent"
        )
        
        assert result is True
    
    def test_log_tool_call(self, guard):
        """测试记录工具调用"""
        result = guard.log_tool_call(
            tool_name="search",
            arguments={"query": "test"},
            agent_name="test-agent"
        )
        
        assert result is True
    
    def test_monitor_decorator(self, guard):
        """测试装饰器监控"""
        @guard.monitor(agent_name="test-agent")
        def test_function():
            return "success"
        
        result = test_function()
        assert result == "success"
        
        # 检查是否记录
        stats = guard.get_statistics(hours=1)
        assert stats["total_operations"] >= 1
    
    def test_monitor_decorator_blocked(self, guard):
        """测试装饰器阻止危险操作"""
        @guard.monitor(agent_name="test-agent")
        def dangerous_function():
            # 模拟危险操作
            guard.rule_engine.rules.append(
                guard.rule_engine.rules[0]  # 添加一个总是阻止的规则
            )
            return "dangerous"
        
        # 应该抛出异常
        with pytest.raises(PermissionError):
            dangerous_function()
    
    def test_context_manager(self, guard):
        """测试上下文管理器"""
        with guard.watch("测试操作", agent_name="test-agent") as op:
            assert op is not None
            assert op.description == "测试操作"
    
    def test_statistics(self, guard):
        """测试统计功能"""
        # 记录几个操作
        guard.log_file_read("/tmp/test1.txt", agent_name="test")
        guard.log_file_read("/tmp/test2.txt", agent_name="test")
        guard.log_network_request("https://example.com", agent_name="test")
        
        stats = guard.get_statistics(hours=1)
        
        assert stats["total_operations"] >= 3
        assert "total_alerts" in stats
        assert "risk_distribution" in stats
    
    def test_get_recent_alerts(self, guard):
        """测试获取最近告警"""
        # 触发一个高风险操作
        guard.log_file_write("~/.ssh/id_rsa", agent_name="test")
        
        alerts = guard.get_recent_alerts(limit=10)
        
        assert len(alerts) > 0
        assert all(hasattr(a, 'id') for a in alerts)
        assert all(hasattr(a, 'risk_level') for a in alerts)
    
    def test_agent_profile_tracking(self, guard):
        """测试 Agent 档案追踪"""
        guard.log_file_read("/tmp/test.txt", agent_name="agent-1")
        guard.log_file_read("/tmp/test.txt", agent_name="agent-1")
        guard.log_file_read("/tmp/test.txt", agent_name="agent-2")
        
        assert "agent-1" in guard.agent_profiles
        assert "agent-2" in guard.agent_profiles
        assert guard.agent_profiles["agent-1"]["total_operations"] == 2
        assert guard.agent_profiles["agent-2"]["total_operations"] == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
