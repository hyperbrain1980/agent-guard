"""
测试配置管理模块
"""

import pytest
import os
import tempfile
from pathlib import Path

from agent_guard.core.config import Config, LogConfig, AlertConfig, SandboxConfig


class TestConfig:
    """测试配置类"""
    
    def test_default_config(self):
        """测试默认配置"""
        config = Config()
        
        assert config.host == "0.0.0.0"
        assert config.port == 8000
        assert config.debug is False
        assert config.db_path == "./agent_guard.db"
    
    def test_log_config(self):
        """测试日志配置"""
        log_config = Config().logging
        
        assert log_config.path == "./logs"
        assert log_config.level == "INFO"
        assert log_config.rotation == "100MB"
        assert log_config.retention == "7d"
    
    def test_alert_config(self):
        """测试告警配置"""
        alert_config = Config().alerting
        
        assert alert_config.level == "medium"
        assert len(alert_config.channels) == 1
        assert alert_config.channels[0].type == "console"
    
    def test_sandbox_config(self):
        """测试沙箱配置"""
        sandbox_config = Config().sandbox
        
        assert sandbox_config.enabled is True
        assert sandbox_config.max_memory == "512MB"
        assert sandbox_config.max_cpu == "50%"
        assert len(sandbox_config.network_whitelist) > 0
    
    def test_load_from_yaml(self):
        """测试从 YAML 加载配置"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("""
agent_guard:
  host: "127.0.0.1"
  port: 9000
  debug: true
  logging:
    path: "./test_logs"
    level: "DEBUG"
""")
            temp_path = f.name
        
        try:
            config = Config.load_from_yaml(temp_path)
            
            assert config.host == "127.0.0.1"
            assert config.port == 9000
            assert config.debug is True
            assert config.logging.path == "./test_logs"
            assert config.logging.level == "DEBUG"
        finally:
            os.unlink(temp_path)
    
    def test_save_to_yaml(self):
        """测试保存配置到 YAML"""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "test_config.yaml"
            
            config = Config()
            config.host = "127.0.0.1"
            config.port = 9000
            config.save_to_yaml(str(config_path))
            
            # 重新加载验证
            loaded_config = Config.load_from_yaml(str(config_path))
            
            assert loaded_config.host == "127.0.0.1"
            assert loaded_config.port == 9000
    
    def test_environment_variables(self):
        """测试环境变量覆盖"""
        os.environ["AGENT_GUARD_HOST"] = "192.168.1.1"
        os.environ["AGENT_GUARD_PORT"] = "8080"
        
        try:
            config = Config()
            
            assert config.host == "192.168.1.1"
            assert config.port == 8080
        finally:
            del os.environ["AGENT_GUARD_HOST"]
            del os.environ["AGENT_GUARD_PORT"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
