"""
配置管理模块

支持 YAML 配置文件和环境变量覆盖
"""

import os
from pathlib import Path
from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class LogConfig(BaseModel):
    """日志配置"""
    path: str = "./logs"
    level: str = "INFO"
    rotation: str = "100MB"
    retention: str = "7d"


class AlertChannel(BaseModel):
    """告警渠道配置"""
    type: str = "console"  # console, email, webhook
    to: Optional[str] = None
    url: Optional[str] = None
    level: str = "medium"


class AlertConfig(BaseModel):
    """告警配置"""
    level: str = "medium"  # low, medium, high, critical
    channels: List[AlertChannel] = [
        AlertChannel(type="console")
    ]


class SandboxConfig(BaseModel):
    """沙箱配置"""
    enabled: bool = True
    max_memory: str = "512MB"
    max_cpu: str = "50%"
    network_whitelist: List[str] = [
        "api.openai.com",
        "api.anthropic.com",
        "api.cohere.com",
    ]


class RuleConfig(BaseModel):
    """规则配置"""
    custom_rules: List[Dict] = []


class Config(BaseSettings):
    """主配置类"""
    
    # 日志配置
    logging: LogConfig = Field(default_factory=LogConfig)
    
    # 告警配置
    alerting: AlertConfig = Field(default_factory=AlertConfig)
    
    # 沙箱配置
    sandbox: SandboxConfig = Field(default_factory=SandboxConfig)
    
    # 规则配置
    rules: RuleConfig = Field(default_factory=RuleConfig)
    
    # 服务器配置
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    
    # 数据库配置
    db_path: str = "./agent_guard.db"
    
    class Config:
        env_prefix = "AGENT_GUARD_"
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    @classmethod
    def load_from_yaml(cls, path: str = "config.yaml") -> "Config":
        """从 YAML 文件加载配置"""
        import yaml
        
        config_path = Path(path)
        if not config_path.exists():
            return cls()
        
        with open(config_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        
        return cls(**data.get("agent_guard", {}))
    
    def save_to_yaml(self, path: str = "config.yaml"):
        """保存配置到 YAML 文件"""
        import yaml
        
        config_path = Path(path)
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            "agent_guard": self.model_dump()
        }
        
        with open(config_path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)


# 全局配置实例
_config: Optional[Config] = None


def get_config() -> Config:
    """获取全局配置"""
    global _config
    if _config is None:
        _config = Config()
    return _config


def set_config(config: Config):
    """设置全局配置"""
    global _config
    _config = config
