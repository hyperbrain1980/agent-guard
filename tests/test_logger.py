"""
测试日志记录器
"""

import pytest
import tempfile
import os
from datetime import datetime, timedelta

from agent_guard.core.logger import OperationLogger
from agent_guard.core.models import Operation, OperationType, RiskLevel, Alert


class TestOperationLogger:
    """测试操作日志记录器"""
    
    @pytest.fixture
    def logger(self):
        """创建测试用的 logger 实例"""
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = os.path.join(temp_dir, "test.db")
            log_path = os.path.join(temp_dir, "logs")
            
            op_logger = OperationLogger(db_path=db_path, log_path=log_path)
            yield op_logger
    
    def test_initialization(self, logger):
        """测试初始化"""
        assert os.path.exists(logger.db_path)
        assert os.path.exists(logger.log_path)
    
    def test_log_operation(self, logger):
        """测试记录操作"""
        op = Operation(
            agent_name="test-agent",
            operation_type=OperationType.FILE_READ,
            description="读取文件",
            path="/etc/passwd",
        )
        
        op_id = logger.log_operation(op)
        
        assert op_id == op.id
        
        # 验证可以查询到
        operations = logger.get_operations(limit=10)
        assert len(operations) > 0
        assert any(o.id == op.id for o in operations)
    
    def test_log_alert(self, logger):
        """测试记录告警"""
        # 先记录操作
        op = Operation(
            agent_name="test-agent",
            operation_type=OperationType.FILE_WRITE,
            description="写入敏感文件",
            path="~/.ssh/id_rsa",
            risk_level=RiskLevel.HIGH,
            risk_score=80,
        )
        logger.log_operation(op)
        
        # 记录告警
        alert = Alert(
            operation_id=op.id,
            risk_level=RiskLevel.HIGH,
            message="高风险操作告警",
            details={"test": "data"},
        )
        
        alert_id = logger.log_alert(alert)
        
        assert alert_id == alert.id
        
        # 验证可以查询到
        alerts = logger.get_alerts(limit=10)
        assert len(alerts) > 0
        assert any(a.id == alert.id for a in alerts)
    
    def test_get_operations_filter(self, logger):
        """测试过滤查询操作"""
        # 记录多个操作
        ops = [
            Operation(agent_name="agent-1", operation_type=OperationType.FILE_READ, description="op1"),
            Operation(agent_name="agent-1", operation_type=OperationType.FILE_WRITE, description="op2"),
            Operation(agent_name="agent-2", operation_type=OperationType.FILE_READ, description="op3"),
        ]
        
        for op in ops:
            logger.log_operation(op)
        
        # 按 Agent 名称过滤
        agent1_ops = logger.get_operations(agent_name="agent-1", limit=10)
        assert len(agent1_ops) == 2
        
        # 按操作类型过滤
        read_ops = logger.get_operations(limit=10)
        assert len(read_ops) == 3
    
    def test_get_alerts_filter(self, logger):
        """测试过滤查询告警"""
        # 记录操作和告警
        op = Operation(
            agent_name="test",
            operation_type=OperationType.FILE_WRITE,
            description="测试",
            risk_level=RiskLevel.HIGH,
        )
        logger.log_operation(op)
        
        alert = Alert(
            operation_id=op.id,
            risk_level=RiskLevel.HIGH,
            message="测试告警",
            status="new",
        )
        logger.log_alert(alert)
        
        # 按状态过滤
        new_alerts = logger.get_alerts(status="new", limit=10)
        assert len(new_alerts) > 0
    
    def test_update_alert_status(self, logger):
        """测试更新告警状态"""
        # 记录告警
        op = Operation(
            agent_name="test",
            operation_type=OperationType.FILE_WRITE,
            description="测试",
            risk_level=RiskLevel.HIGH,
        )
        logger.log_operation(op)
        
        alert = Alert(
            operation_id=op.id,
            risk_level=RiskLevel.HIGH,
            message="测试告警",
            status="new",
        )
        logger.log_alert(alert)
        
        # 更新状态
        logger.update_alert_status(alert.id, "acknowledged", handled_by="test-user")
        
        # 验证更新
        alerts = logger.get_alerts(status="acknowledged", limit=10)
        assert len(alerts) > 0
        assert alerts[0].handled_by == "test-user"
    
    def test_get_statistics(self, logger):
        """测试获取统计信息"""
        # 记录多个操作
        for i in range(10):
            op = Operation(
                agent_name="test",
                operation_type=OperationType.FILE_READ,
                description=f"操作{i}",
                risk_level=RiskLevel.LOW if i < 8 else RiskLevel.HIGH,
            )
            logger.log_operation(op)
        
        stats = logger.get_statistics(hours=1)
        
        assert stats["total_operations"] == 10
        assert "blocked_operations" in stats
        assert "total_alerts" in stats
        assert "risk_distribution" in stats
    
    def test_generate_audit_report(self, logger):
        """测试生成审计报告"""
        # 记录一些操作
        start_time = datetime.now() - timedelta(hours=1)
        
        for i in range(5):
            op = Operation(
                agent_name="test",
                operation_type=OperationType.FILE_READ,
                description=f"操作{i}",
            )
            logger.log_operation(op)
        
        # 生成报告
        report = logger.generate_audit_report(
            start_time=start_time,
            end_time=datetime.now(),
        )
        
        assert report.total_operations == 5
        assert len(report.operations) == 5
        assert len(report.recommendations) > 0
    
    def test_json_log_file(self, logger):
        """测试 JSONL 日志文件"""
        op = Operation(
            agent_name="test",
            operation_type=OperationType.FILE_READ,
            description="测试",
        )
        logger.log_operation(op)
        
        # 检查 JSONL 文件
        log_file = logger.log_path / f"operations_{datetime.now().strftime('%Y-%m-%d')}.jsonl"
        assert os.path.exists(log_file)
        
        # 验证内容
        with open(log_file, 'r') as f:
            content = f.read()
            assert op.id in content


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
