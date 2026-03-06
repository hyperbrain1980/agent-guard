"""
测试规则引擎
"""

import pytest

from agent_guard.core.rule_engine import Rule, RuleEngine
from agent_guard.core.models import Operation, OperationType, RiskLevel
from agent_guard.core.config import Config


class TestRule:
    """测试单条规则"""
    
    def test_rule_evaluation(self):
        """测试规则评估"""
        rule = Rule(
            name="测试规则",
            condition="type == 'file.read' and path == '/etc/passwd'",
            action="block",
            risk_score=80,
        )
        
        # 匹配的操作
        op_match = Operation(
            agent_name="test",
            operation_type=OperationType.FILE_READ,
            description="读取文件",
            path="/etc/passwd",
        )
        
        # 不匹配的操作
        op_no_match = Operation(
            agent_name="test",
            operation_type=OperationType.FILE_WRITE,
            description="写入文件",
            path="/tmp/test.txt",
        )
        
        assert rule.evaluate(op_match, {}) is True
        assert rule.evaluate(op_no_match, {}) is False
    
    def test_rule_with_regex(self):
        """测试带正则的规则"""
        rule = Rule(
            name="SSH 文件规则",
            condition="path and re.search(r'\\.ssh', str(path))",
            action="block",
            risk_score=90,
        )
        
        op_ssh = Operation(
            agent_name="test",
            operation_type=OperationType.FILE_READ,
            description="读取 SSH",
            path="~/.ssh/id_rsa",
        )
        
        op_normal = Operation(
            agent_name="test",
            operation_type=OperationType.FILE_READ,
            description="读取普通文件",
            path="/tmp/test.txt",
        )
        
        assert rule.evaluate(op_ssh, {}) is True
        assert rule.evaluate(op_normal, {}) is False


class TestRuleEngine:
    """测试规则引擎"""
    
    def test_engine_initialization(self):
        """测试引擎初始化"""
        engine = RuleEngine()
        
        # 应该有默认规则
        assert len(engine.rules) > 0
    
    def test_default_rules(self):
        """测试默认规则"""
        engine = RuleEngine()
        
        # 测试阻止删除家目录
        op_delete_home = Operation(
            agent_name="test",
            operation_type=OperationType.FILE_DELETE,
            description="删除家目录文件",
            path="~/important.txt",
        )
        
        risk_level, action, matched = engine.evaluate_operation(op_delete_home)
        
        assert action == "block"
        assert risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]
        assert len(matched) > 0
    
    def test_ssh_write_block(self):
        """测试阻止写入 SSH 目录"""
        engine = RuleEngine()
        
        op_ssh_write = Operation(
            agent_name="test",
            operation_type=OperationType.FILE_WRITE,
            description="写入 SSH",
            path="~/.ssh/config",
        )
        
        risk_level, action, matched = engine.evaluate_operation(op_ssh_write)
        
        assert action == "block"
        assert risk_level == RiskLevel.CRITICAL
    
    def test_sudo_command_block(self):
        """测试阻止 sudo 命令"""
        engine = RuleEngine()
        
        op_sudo = Operation(
            agent_name="test",
            operation_type=OperationType.COMMAND_EXEC,
            description="执行 sudo",
            command="sudo apt update",
        )
        
        risk_level, action, matched = engine.evaluate_operation(op_sudo)
        
        assert action == "block"
        assert risk_level == RiskLevel.CRITICAL
    
    def test_rm_rf_block(self):
        """测试阻止 rm -rf 命令"""
        engine = RuleEngine()
        
        op_rm = Operation(
            agent_name="test",
            operation_type=OperationType.COMMAND_EXEC,
            description="执行 rm -rf",
            command="rm -rf /tmp/*",
        )
        
        risk_level, action, matched = engine.evaluate_operation(op_rm)
        
        assert action == "block"
        assert risk_level == RiskLevel.CRITICAL
    
    def test_normal_operation_allowed(self):
        """测试正常操作被允许"""
        engine = RuleEngine()
        
        op_normal = Operation(
            agent_name="test",
            operation_type=OperationType.FILE_READ,
            description="读取普通文件",
            path="/tmp/test.txt",
        )
        
        risk_level, action, matched = engine.evaluate_operation(op_normal)
        
        assert action == "allow"
        assert risk_level == RiskLevel.LOW
    
    def test_risk_score_calculation(self):
        """测试风险分数计算"""
        engine = RuleEngine()
        
        # 多个规则匹配时取最高分
        op_multi = Operation(
            agent_name="test",
            operation_type=OperationType.FILE_WRITE,
            description="写入敏感文件",
            path="~/.ssh/id_rsa",
        )
        
        risk_level, action, matched = engine.evaluate_operation(op_multi)
        
        assert risk_level.to_score() >= 80
    
    def test_custom_rules(self):
        """测试自定义规则"""
        config = Config()
        config.rules.custom_rules = [
            {
                "name": "禁止 Python 文件",
                "condition": "path and str(path).endswith('.py')",
                "action": "block",
                "risk_score": 60,
            }
        ]
        
        engine = RuleEngine(config=config)
        
        op_py = Operation(
            agent_name="test",
            operation_type=OperationType.FILE_DELETE,
            description="删除 Python 文件",
            path="/tmp/test.py",
        )
        
        risk_level, action, matched = engine.evaluate_operation(op_py)
        
        assert action == "block"
        assert "禁止 Python 文件" in matched
    
    def test_alert_creation(self):
        """测试告警创建"""
        engine = RuleEngine()
        
        op_high_risk = Operation(
            agent_name="test",
            operation_type=OperationType.FILE_WRITE,
            description="写入 SSH",
            path="~/.ssh/id_rsa",
        )
        
        risk_level, action, matched = engine.evaluate_operation(op_high_risk)
        alert = engine.create_alert(op_high_risk, risk_level, action, matched)
        
        assert alert is not None
        assert alert.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]
        assert "阻止" in alert.message or "高风险" in alert.message
    
    def test_no_alert_for_low_risk(self):
        """测试低风险不创建告警"""
        engine = RuleEngine()
        
        op_low = Operation(
            agent_name="test",
            operation_type=OperationType.FILE_READ,
            description="读取普通文件",
            path="/tmp/test.txt",
        )
        
        risk_level, action, matched = engine.evaluate_operation(op_low)
        alert = engine.create_alert(op_low, risk_level, action, matched)
        
        assert alert is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
