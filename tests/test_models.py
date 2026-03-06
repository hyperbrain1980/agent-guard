"""
测试数据模型
"""

import pytest
from datetime import datetime

from agent_guard.core.models import (
    Operation, OperationType, RiskLevel, Alert,
    AgentProfile, AuditReport
)


class TestRiskLevel:
    """测试风险等级"""
    
    def test_risk_level_values(self):
        """测试风险等级值"""
        assert RiskLevel.LOW.value == "low"
        assert RiskLevel.MEDIUM.value == "medium"
        assert RiskLevel.HIGH.value == "high"
        assert RiskLevel.CRITICAL.value == "critical"
    
    def test_risk_level_to_score(self):
        """测试风险等级转分数"""
        assert RiskLevel.LOW.to_score() == 20
        assert RiskLevel.MEDIUM.to_score() == 50
        assert RiskLevel.HIGH.to_score() == 80
        assert RiskLevel.CRITICAL.to_score() == 100
    
    def test_risk_level_from_score(self):
        """测试从分数转换风险等级"""
        assert RiskLevel.from_score(10) == RiskLevel.LOW
        assert RiskLevel.from_score(20) == RiskLevel.LOW
        assert RiskLevel.from_score(30) == RiskLevel.MEDIUM
        assert RiskLevel.from_score(50) == RiskLevel.MEDIUM
        assert RiskLevel.from_score(60) == RiskLevel.HIGH
        assert RiskLevel.from_score(80) == RiskLevel.HIGH
        assert RiskLevel.from_score(90) == RiskLevel.CRITICAL
        assert RiskLevel.from_score(100) == RiskLevel.CRITICAL


class TestOperation:
    """测试操作记录"""
    
    def test_create_operation(self):
        """测试创建操作记录"""
        op = Operation(
            agent_name="test-agent",
            operation_type=OperationType.FILE_READ,
            description="读取文件",
            path="/etc/passwd",
        )
        
        assert op.agent_name == "test-agent"
        assert op.operation_type == "file.read"
        assert op.description == "读取文件"
        assert op.path == "/etc/passwd"
        assert op.risk_score == 0
        assert op.risk_level == RiskLevel.LOW
        assert op.status == "pending"
    
    def test_operation_with_metadata(self):
        """测试带元数据的操作"""
        op = Operation(
            agent_name="test-agent",
            operation_type=OperationType.NETWORK_REQUEST,
            description="API 调用",
            url="https://api.example.com",
            metadata={"method": "POST", "timeout": 30},
        )
        
        assert op.url == "https://api.example.com"
        assert op.metadata["method"] == "POST"
        assert op.metadata["timeout"] == 30
    
    def test_operation_auto_id(self):
        """测试自动生成 ID"""
        op1 = Operation(
            agent_name="test-agent",
            operation_type=OperationType.FILE_READ,
            description="操作 1",
        )
        op2 = Operation(
            agent_name="test-agent",
            operation_type=OperationType.FILE_READ,
            description="操作 2",
        )
        
        assert op1.id != op2.id
        assert len(op1.id) > 0
        assert len(op2.id) > 0


class TestAlert:
    """测试告警记录"""
    
    def test_create_alert(self):
        """测试创建告警"""
        alert = Alert(
            operation_id="op123",
            risk_level=RiskLevel.HIGH,
            message="检测到高风险操作",
            details={"rule": "test_rule"},
        )
        
        assert alert.operation_id == "op123"
        assert alert.risk_level == RiskLevel.HIGH
        assert alert.message == "检测到高风险操作"
        assert alert.details["rule"] == "test_rule"
        assert alert.status == "new"
    
    def test_alert_update_status(self):
        """测试更新告警状态"""
        alert = Alert(
            operation_id="op123",
            risk_level=RiskLevel.MEDIUM,
            message="测试告警",
        )
        
        assert alert.status == "new"
        
        alert.status = "acknowledged"
        assert alert.status == "acknowledged"
        
        alert.status = "resolved"
        assert alert.status == "resolved"


class TestAgentProfile:
    """测试 Agent 档案"""
    
    def test_create_profile(self):
        """测试创建 Agent 档案"""
        profile = AgentProfile(
            name="test-agent",
            framework="langchain",
            version="1.0.0",
        )
        
        assert profile.name == "test-agent"
        assert profile.framework == "langchain"
        assert profile.version == "1.0.0"
        assert profile.total_operations == 0
        assert profile.blocked_operations == 0
    
    def test_profile_statistics(self):
        """测试档案统计"""
        profile = AgentProfile(
            name="test-agent",
            framework="langchain",
            version="1.0.0",
            total_operations=100,
            blocked_operations=5,
            avg_risk_score=25.5,
        )
        
        assert profile.total_operations == 100
        assert profile.blocked_operations == 5
        assert profile.avg_risk_score == 25.5


class TestAuditReport:
    """测试审计报告"""
    
    def test_create_report(self):
        """测试创建审计报告"""
        start = datetime(2026, 3, 6, 0, 0, 0)
        end = datetime(2026, 3, 6, 23, 59, 59)
        
        report = AuditReport(
            start_time=start,
            end_time=end,
            total_operations=100,
            blocked_operations=5,
            alerts_generated=10,
            risk_distribution={"low": 80, "medium": 15, "high": 5},
        )
        
        assert report.start_time == start
        assert report.end_time == end
        assert report.total_operations == 100
        assert report.blocked_operations == 5
        assert report.alerts_generated == 10
        assert report.risk_distribution["low"] == 80


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
