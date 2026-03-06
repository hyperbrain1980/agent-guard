"""
数据模型定义

定义操作、风险等级、告警等核心数据结构
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    """风险等级"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
    
    def to_score(self) -> int:
        """转换为分数"""
        scores = {
            RiskLevel.LOW: 20,
            RiskLevel.MEDIUM: 50,
            RiskLevel.HIGH: 80,
            RiskLevel.CRITICAL: 100,
        }
        return scores[self]
    
    @classmethod
    def from_score(cls, score: int) -> "RiskLevel":
        """从分数转换"""
        if score <= 20:
            return cls.LOW
        elif score <= 50:
            return cls.MEDIUM
        elif score <= 80:
            return cls.HIGH
        else:
            return cls.CRITICAL


class OperationType(str, Enum):
    """操作类型"""
    FILE_READ = "file.read"
    FILE_WRITE = "file.write"
    FILE_DELETE = "file.delete"
    NETWORK_REQUEST = "network.request"
    COMMAND_EXEC = "command.exec"
    API_CALL = "api.call"
    MEMORY_ACCESS = "memory.access"
    TOOL_CALL = "tool.call"


class Operation(BaseModel):
    """操作记录"""
    id: str = Field(default_factory=lambda: datetime.now().strftime("%Y%m%d%H%M%S%f"))
    timestamp: datetime = Field(default_factory=datetime.now)
    operation_type: OperationType
    agent_name: str
    description: str
    
    # 操作详情
    path: Optional[str] = None  # 文件路径
    url: Optional[str] = None  # 网络 URL
    command: Optional[str] = None  # 命令
    tool_name: Optional[str] = None  # 工具名称
    
    # 元数据
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    # 风险评估
    risk_score: int = 0
    risk_level: RiskLevel = RiskLevel.LOW
    
    # 执行状态
    status: str = "pending"  # pending, allowed, blocked, confirmed
    response_time_ms: Optional[int] = None
    
    class Config:
        use_enum_values = True


class Alert(BaseModel):
    """告警记录"""
    id: str = Field(default_factory=lambda: datetime.now().strftime("%Y%m%d%H%M%S%f"))
    timestamp: datetime = Field(default_factory=datetime.now)
    operation_id: str
    risk_level: RiskLevel
    message: str
    details: Dict[str, Any] = Field(default_factory=dict)
    
    # 处理状态
    status: str = "new"  # new, acknowledged, resolved, false_positive
    handled_by: Optional[str] = None
    handled_at: Optional[datetime] = None
    notes: Optional[str] = None
    
    class Config:
        use_enum_values = True


class AgentProfile(BaseModel):
    """Agent 档案"""
    name: str
    framework: str  # langchain, qwen-agent, etc.
    version: str
    created_at: datetime = Field(default_factory=datetime.now)
    
    # 统计信息
    total_operations: int = 0
    blocked_operations: int = 0
    avg_risk_score: float = 0.0
    last_active: Optional[datetime] = None
    
    # 权限配置
    allowed_tools: List[str] = []
    blocked_paths: List[str] = []
    network_whitelist: List[str] = []


class AuditReport(BaseModel):
    """审计报告"""
    id: str = Field(default_factory=lambda: datetime.now().strftime("%Y%m%d%H%M%S%f"))
    start_time: datetime
    end_time: datetime
    generated_at: datetime = Field(default_factory=datetime.now)
    
    # 统计
    total_operations: int = 0
    blocked_operations: int = 0
    alerts_generated: int = 0
    
    # 风险分布
    risk_distribution: Dict[str, int] = {}
    
    # 详情
    operations: List[Operation] = []
    alerts: List[Alert] = []
    
    # 建议
    recommendations: List[str] = []
