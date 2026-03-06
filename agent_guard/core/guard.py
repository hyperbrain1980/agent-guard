"""
AgentGuard 主监控器

核心安全监控引擎
"""

import time
from datetime import datetime
from typing import Any, Dict, List, Optional, Callable
from functools import wraps
from contextlib import contextmanager

import structlog
from .models import Operation, OperationType, RiskLevel, Alert
from .config import Config, get_config
from .logger import OperationLogger
from .rule_engine import RuleEngine

logger = structlog.get_logger()


class AgentGuard:
    """Agent 安全监控器"""
    
    def __init__(
        self,
        config: Optional[Config] = None,
        db_path: str = "./agent_guard.db",
        log_path: str = "./logs",
    ):
        self.config = config or get_config()
        self.db_path = db_path
        self.log_path = log_path
        
        # 初始化组件
        self.logger = OperationLogger(db_path=db_path, log_path=log_path)
        self.rule_engine = RuleEngine(config=self.config)
        
        # Agent 档案
        self.agent_profiles: Dict[str, Any] = {}
        
        logger.info(
            "AgentGuard initialized",
            db_path=db_path,
            log_path=log_path,
        )
    
    def monitor(self, func: Optional[Callable] = None, *, agent_name: str = "default"):
        """
        装饰器：监控函数执行
        
        用法:
            @guard.monitor
            def my_agent_task():
                pass
            
            @guard.monitor(agent_name="research-agent")
            def another_task():
                pass
        """
        def decorator(fn: Callable):
            @wraps(fn)
            def wrapper(*args, **kwargs):
                # 记录开始
                start_time = time.time()
                operation = self._create_operation(
                    agent_name=agent_name,
                    operation_type=OperationType.COMMAND_EXEC,
                    description=f"执行函数：{fn.__name__}",
                    command=fn.__name__,
                )
                
                try:
                    # 评估风险
                    risk_level, action, matched_rules = self.rule_engine.evaluate_operation(
                        operation
                    )
                    operation.risk_level = risk_level
                    operation.risk_score = risk_level.to_score()
                    
                    # 执行动作
                    if action == "block":
                        operation.status = "blocked"
                        self._handle_block(operation, matched_rules)
                        raise PermissionError(f"Operation blocked: {fn.__name__}")
                    
                    elif action == "require_confirm":
                        if not self._confirm_operation(operation):
                            operation.status = "blocked"
                            self._handle_block(operation, matched_rules)
                            raise PermissionError(f"Operation denied: {fn.__name__}")
                    
                    # 执行函数
                    operation.status = "allowed"
                    result = fn(*args, **kwargs)
                    
                    # 记录完成
                    operation.response_time_ms = int((time.time() - start_time) * 1000)
                    self._log_operation(operation)
                    
                    return result
                
                except Exception as e:
                    operation.status = "error"
                    operation.response_time_ms = int((time.time() - start_time) * 1000)
                    self._log_operation(operation)
                    raise
            
            return wrapper
        
        if func is not None:
            return decorator(func)
        return decorator
    
    @contextmanager
    def watch(self, description: str, agent_name: str = "default"):
        """
        上下文管理器：监控代码块
        
        用法:
            with guard.watch("文件操作"):
                with open("file.txt", "w") as f:
                    f.write("data")
        """
        operation = self._create_operation(
            agent_name=agent_name,
            operation_type=OperationType.FILE_WRITE,
            description=description,
        )
        
        try:
            # 评估风险
            risk_level, action, matched_rules = self.rule_engine.evaluate_operation(
                operation
            )
            operation.risk_level = risk_level
            operation.risk_score = risk_level.to_score()
            
            # 执行动作
            if action == "block":
                operation.status = "blocked"
                self._handle_block(operation, matched_rules)
                raise PermissionError(f"Operation blocked: {description}")
            
            elif action == "require_confirm":
                if not self._confirm_operation(operation):
                    operation.status = "blocked"
                    self._handle_block(operation, matched_rules)
                    raise PermissionError(f"Operation denied: {description}")
            
            operation.status = "allowed"
            yield operation
            
        except Exception as e:
            operation.status = "error"
            raise
        finally:
            self._log_operation(operation)
    
    def log_file_read(self, path: str, agent_name: str = "default"):
        """记录文件读取操作"""
        operation = self._create_operation(
            agent_name=agent_name,
            operation_type=OperationType.FILE_READ,
            description=f"读取文件：{path}",
            path=path,
        )
        self._evaluate_and_log(operation)
        return operation.status == "allowed"
    
    def log_file_write(self, path: str, agent_name: str = "default"):
        """记录文件写入操作"""
        operation = self._create_operation(
            agent_name=agent_name,
            operation_type=OperationType.FILE_WRITE,
            description=f"写入文件：{path}",
            path=path,
        )
        self._evaluate_and_log(operation)
        return operation.status == "allowed"
    
    def log_network_request(
        self,
        url: str,
        method: str = "GET",
        agent_name: str = "default",
    ):
        """记录网络请求"""
        operation = self._create_operation(
            agent_name=agent_name,
            operation_type=OperationType.NETWORK_REQUEST,
            description=f"{method} 请求：{url}",
            url=url,
            metadata={"method": method},
        )
        self._evaluate_and_log(operation)
        return operation.status == "allowed"
    
    def log_tool_call(
        self,
        tool_name: str,
        arguments: Optional[Dict] = None,
        agent_name: str = "default",
    ):
        """记录工具调用"""
        operation = self._create_operation(
            agent_name=agent_name,
            operation_type=OperationType.TOOL_CALL,
            description=f"调用工具：{tool_name}",
            tool_name=tool_name,
            metadata={"arguments": arguments or {}},
        )
        self._evaluate_and_log(operation)
        return operation.status == "allowed"
    
    def _create_operation(
        self,
        agent_name: str,
        operation_type: OperationType,
        description: str,
        **kwargs,
    ) -> Operation:
        """创建操作记录"""
        operation = Operation(
            agent_name=agent_name,
            operation_type=operation_type,
            description=description,
            **kwargs,
        )
        
        # 更新 Agent 档案
        self._update_agent_profile(agent_name)
        
        return operation
    
    def _evaluate_and_log(self, operation: Operation):
        """评估并记录操作"""
        start_time = time.time()
        
        # 风险评估
        risk_level, action, matched_rules = self.rule_engine.evaluate_operation(operation)
        operation.risk_level = risk_level
        operation.risk_score = risk_level.to_score()
        
        # 执行动作
        if action == "block":
            operation.status = "blocked"
            self._handle_block(operation, matched_rules)
        elif action == "require_confirm":
            if self._confirm_operation(operation):
                operation.status = "allowed"
            else:
                operation.status = "blocked"
                self._handle_block(operation, matched_rules)
        else:
            operation.status = "allowed"
        
        # 记录响应时间
        operation.response_time_ms = int((time.time() - start_time) * 1000)
        
        # 记录日志
        self._log_operation(operation)
    
    def _log_operation(self, operation: Operation):
        """记录操作日志"""
        self.logger.log_operation(operation)
        
        # 检查是否需要创建告警
        risk_level, action, matched_rules = self.rule_engine.evaluate_operation(operation)
        alert = self.rule_engine.create_alert(operation, risk_level, action, matched_rules)
        
        if alert:
            self.logger.log_alert(alert)
            self._send_alert_notification(alert)
    
    def _handle_block(self, operation: Operation, matched_rules: List[str]):
        """处理被阻止的操作"""
        logger.warning(
            "Operation blocked",
            operation_id=operation.id,
            rules=matched_rules,
        )
    
    def _confirm_operation(self, operation: Operation) -> bool:
        """确认操作（默认自动通过，可扩展为人工确认）"""
        # TODO: 实现人工确认流程（Web UI 确认、邮件确认等）
        return True
    
    def _send_alert_notification(self, alert: Alert):
        """发送告警通知"""
        # TODO: 实现通知发送（控制台、邮件、Webhook 等）
        logger.warning("Alert notification", alert_id=alert.id, level=alert.risk_level)
    
    def _update_agent_profile(self, agent_name: str):
        """更新 Agent 档案"""
        if agent_name not in self.agent_profiles:
            self.agent_profiles[agent_name] = {
                "name": agent_name,
                "total_operations": 0,
                "blocked_operations": 0,
                "last_active": datetime.now(),
            }
        
        self.agent_profiles[agent_name]["total_operations"] += 1
        self.agent_profiles[agent_name]["last_active"] = datetime.now()
    
    def get_statistics(self, hours: int = 24) -> dict:
        """获取统计信息"""
        return self.logger.get_statistics(hours=hours)
    
    def get_recent_alerts(self, limit: int = 50) -> List[Alert]:
        """获取最近的告警"""
        return self.logger.get_alerts(limit=limit)
    
    def generate_report(
        self,
        start_time: datetime,
        end_time: datetime,
    ):
        """生成审计报告"""
        return self.logger.generate_audit_report(start_time, end_time)
