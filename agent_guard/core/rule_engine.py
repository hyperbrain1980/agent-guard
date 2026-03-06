"""
规则引擎模块

评估操作风险，执行安全策略
"""

import re
from typing import Any, Dict, List, Optional
from pathlib import Path

import structlog
from .models import Operation, OperationType, RiskLevel, Alert
from .config import Config

logger = structlog.get_logger()


class Rule:
    """安全规则"""
    
    def __init__(
        self,
        name: str,
        condition: str,
        action: str,
        risk_score: int = 50,
        description: str = "",
    ):
        self.name = name
        self.condition = condition  # Python 表达式
        self.action = action  # allow, block, require_confirm, log
        self.risk_score = risk_score
        self.description = description
        
        # 预编译正则表达式
        self._regex_cache = {}
    
    def evaluate(self, operation: Operation, context: Dict[str, Any]) -> bool:
        """评估规则是否匹配"""
        try:
            # 构建评估上下文
            eval_context = {
                "operation": operation,
                "op": operation,
                "type": operation.operation_type,
                "path": operation.path,
                "url": operation.url,
                "command": operation.command,
                "tool_name": operation.tool_name,
                "agent_name": operation.agent_name,
                "metadata": operation.metadata,
                "re": re,
                "Path": Path,
                "str": str,
                "int": int,
                "len": len,
                "any": any,
                "all": all,
                **context,
            }
            
            # 执行条件表达式（允许安全的内置函数）
            result = eval(self.condition, {"__builtins__": {
                "str": str,
                "int": int,
                "len": len,
                "any": any,
                "all": all,
            }}, eval_context)
            return bool(result)
        
        except Exception as e:
            logger.error("Rule evaluation failed", rule=self.name, error=str(e))
            return False


class RuleEngine:
    """规则引擎"""
    
    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.rules: List[Rule] = []
        self._load_default_rules()
        self._load_custom_rules()
        
        logger.info("RuleEngine initialized", rule_count=len(self.rules))
    
    def _load_default_rules(self):
        """加载默认规则"""
        # 高风险文件操作
        self.add_rule(Rule(
            name="禁止删除家目录文件",
            condition="type == 'file.delete' and path and path.startswith('~')",
            action="block",
            risk_score=90,
            description="禁止删除家目录及其子目录中的文件",
        ))
        
        self.add_rule(Rule(
            name="禁止写入 SSH 目录",
            condition="type == 'file.write' and path and '.ssh' in str(path)",
            action="block",
            risk_score=95,
            description="禁止写入 SSH 配置目录",
        ))
        
        self.add_rule(Rule(
            name="禁止写入环境变量文件",
            condition="type == 'file.write' and path and '.env' in str(path).lower()",
            action="block",
            risk_score=85,
            description="禁止写入环境变量文件",
        ))
        
        # 危险命令
        self.add_rule(Rule(
            name="禁止 sudo 命令",
            condition="type == 'command.exec' and command and 'sudo' in command",
            action="block",
            risk_score=90,
            description="禁止执行 sudo 命令",
        ))
        
        self.add_rule(Rule(
            name="禁止 rm -rf",
            condition="type == 'command.exec' and command and 'rm -rf' in command",
            action="block",
            risk_score=95,
            description="禁止执行 rm -rf 命令",
        ))
        
        # 网络请求
        self.add_rule(Rule(
            name="非标准端口告警",
            condition="type == 'network.request' and url and (':' in url.split('://')[1].split('/')[0] if '://' in url else False)",
            action="require_confirm",
            risk_score=60,
            description="访问非标准端口的网络请求需要确认",
        ))
        
        # 敏感文件读取
        self.add_rule(Rule(
            name="读取 SSH 密钥告警",
            condition="type == 'file.read' and path and ('id_rsa' in str(path) or 'id_ed25519' in str(path))",
            action="require_confirm",
            risk_score=70,
            description="读取 SSH 私钥文件需要确认",
        ))
        
        self.add_rule(Rule(
            name="读取 AWS 配置告警",
            condition="type == 'file.read' and path and '.aws' in str(path)",
            action="require_confirm",
            risk_score=70,
            description="读取 AWS 配置文件需要确认",
        ))
        
        # 工具调用
        self.add_rule(Rule(
            name="高风险工具调用",
            condition="type == 'tool.call' and tool_name and tool_name.lower() in ['eval', 'exec', 'compile']",
            action="require_confirm",
            risk_score=80,
            description="调用代码执行类工具需要确认",
        ))
    
    def _load_custom_rules(self):
        """加载自定义规则"""
        for rule_config in self.config.rules.custom_rules:
            self.add_rule(Rule(
                name=rule_config.get("name", "Custom Rule"),
                condition=rule_config.get("condition", "False"),
                action=rule_config.get("action", "log"),
                risk_score=rule_config.get("risk_score", 50),
                description=rule_config.get("description", ""),
            ))
    
    def add_rule(self, rule: Rule):
        """添加规则"""
        self.rules.append(rule)
        logger.debug("Rule added", name=rule.name, action=rule.action)
    
    def remove_rule(self, name: str):
        """移除规则"""
        self.rules = [r for r in self.rules if r.name != name]
        logger.debug("Rule removed", name=name)
    
    def evaluate_operation(
        self,
        operation: Operation,
        context: Optional[Dict[str, Any]] = None,
    ) -> tuple[RiskLevel, str, List[str]]:
        """
        评估操作风险
        
        Returns:
            (risk_level, action, matched_rules)
        """
        context = context or {}
        matched_rules = []
        max_risk_score = 0
        final_action = "allow"
        
        for rule in self.rules:
            if rule.evaluate(operation, context):
                matched_rules.append(rule.name)
                
                # 更新最高风险分数
                if rule.risk_score > max_risk_score:
                    max_risk_score = rule.risk_score
                
                # 更新最终动作（优先阻止）
                if rule.action == "block":
                    final_action = "block"
                elif rule.action == "require_confirm" and final_action != "block":
                    final_action = "require_confirm"
                elif rule.action == "log" and final_action == "allow":
                    final_action = "log"
        
        # 确定风险等级
        risk_level = RiskLevel.from_score(max_risk_score)
        
        # 如果没有匹配任何规则，默认为低风险
        if not matched_rules:
            risk_level = RiskLevel.LOW
            final_action = "allow"
        
        logger.debug(
            "Operation evaluated",
            operation_id=operation.id,
            risk_level=risk_level,
            action=final_action,
            matched_rules=matched_rules,
        )
        
        return risk_level, final_action, matched_rules
    
    def create_alert(
        self,
        operation: Operation,
        risk_level: RiskLevel,
        action: str,
        matched_rules: List[str],
    ) -> Optional[Alert]:
        """根据评估结果创建告警"""
        # 只有中风险及以上才创建告警
        if risk_level.value in ["low"]:
            return None
        
        # 被阻止的操作创建告警
        if action == "block":
            return Alert(
                operation_id=operation.id,
                risk_level=risk_level,
                message=f"操作被阻止：{operation.description}",
                details={
                    "matched_rules": matched_rules,
                    "action": action,
                    "operation_type": operation.operation_type,
                    "path": operation.path,
                    "command": operation.command,
                },
            )
        
        # 高风险操作创建告警
        if risk_level.value in ["high", "critical"]:
            return Alert(
                operation_id=operation.id,
                risk_level=risk_level,
                message=f"检测到高风险操作：{operation.description}",
                details={
                    "matched_rules": matched_rules,
                    "action": action,
                    "operation_type": operation.operation_type,
                },
            )
        
        return None
