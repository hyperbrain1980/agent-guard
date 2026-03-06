"""
日志记录器模块

负责记录所有 Agent 操作到数据库和文件
"""

import asyncio
import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional
from contextlib import contextmanager

import structlog
from .models import Operation, Alert, RiskLevel, AuditReport

logger = structlog.get_logger()


class OperationLogger:
    """操作日志记录器"""
    
    def __init__(self, db_path: str = "./agent_guard.db", log_path: str = "./logs"):
        self.db_path = Path(db_path)
        self.log_path = Path(log_path)
        self.log_path.mkdir(parents=True, exist_ok=True)
        
        self._init_database()
        logger.info("OperationLogger initialized", db_path=str(self.db_path))
    
    def _init_database(self):
        """初始化数据库"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # 操作记录表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS operations (
                    id TEXT PRIMARY KEY,
                    timestamp TEXT,
                    operation_type TEXT,
                    agent_name TEXT,
                    description TEXT,
                    path TEXT,
                    url TEXT,
                    command TEXT,
                    tool_name TEXT,
                    metadata TEXT,
                    risk_score INTEGER,
                    risk_level TEXT,
                    status TEXT,
                    response_time_ms INTEGER
                )
            """)
            
            # 告警记录表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    id TEXT PRIMARY KEY,
                    timestamp TEXT,
                    operation_id TEXT,
                    risk_level TEXT,
                    message TEXT,
                    details TEXT,
                    status TEXT,
                    handled_by TEXT,
                    handled_at TEXT,
                    notes TEXT,
                    FOREIGN KEY (operation_id) REFERENCES operations(id)
                )
            """)
            
            # Agent 档案表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS agent_profiles (
                    name TEXT PRIMARY KEY,
                    framework TEXT,
                    version TEXT,
                    created_at TEXT,
                    total_operations INTEGER DEFAULT 0,
                    blocked_operations INTEGER DEFAULT 0,
                    avg_risk_score REAL DEFAULT 0.0,
                    last_active TEXT
                )
            """)
            
            # 创建索引
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_ops_timestamp ON operations(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_ops_agent ON operations(agent_name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_ops_risk ON operations(risk_level)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_alerts_timestamp ON alerts(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_alerts_status ON alerts(status)")
            
            conn.commit()
    
    @contextmanager
    def _get_connection(self):
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def log_operation(self, operation: Operation) -> str:
        """记录操作"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO operations 
                (id, timestamp, operation_type, agent_name, description, path, url, command, 
                 tool_name, metadata, risk_score, risk_level, status, response_time_ms)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                operation.id,
                operation.timestamp.isoformat(),
                operation.operation_type,
                operation.agent_name,
                operation.description,
                operation.path,
                operation.url,
                operation.command,
                operation.tool_name,
                json.dumps(operation.metadata),
                operation.risk_score,
                operation.risk_level,
                operation.status,
                operation.response_time_ms,
            ))
            
            conn.commit()
        
        # 同时写入 JSON 日志文件
        self._write_json_log(operation)
        
        logger.debug("Operation logged", operation_id=operation.id, type=operation.operation_type)
        return operation.id
    
    def _write_json_log(self, operation: Operation):
        """写入 JSON 日志文件"""
        log_file = self.log_path / f"operations_{datetime.now().strftime('%Y-%m-%d')}.jsonl"
        
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(operation.model_dump_json() + "\n")
    
    def log_alert(self, alert: Alert) -> str:
        """记录告警"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO alerts 
                (id, timestamp, operation_id, risk_level, message, details, 
                 status, handled_by, handled_at, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                alert.id,
                alert.timestamp.isoformat(),
                alert.operation_id,
                alert.risk_level,
                alert.message,
                json.dumps(alert.details),
                alert.status,
                alert.handled_by,
                alert.handled_at.isoformat() if alert.handled_at else None,
                alert.notes,
            ))
            
            conn.commit()
        
        logger.warning("Alert logged", alert_id=alert.id, level=alert.risk_level)
        return alert.id
    
    def get_operations(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        agent_name: Optional[str] = None,
        risk_level: Optional[RiskLevel] = None,
        limit: int = 100,
    ) -> List[Operation]:
        """查询操作记录"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            query = "SELECT * FROM operations WHERE 1=1"
            params = []
            
            if start_time:
                query += " AND timestamp >= ?"
                params.append(start_time.isoformat())
            
            if end_time:
                query += " AND timestamp <= ?"
                params.append(end_time.isoformat())
            
            if agent_name:
                query += " AND agent_name = ?"
                params.append(agent_name)
            
            if risk_level:
                query += " AND risk_level = ?"
                params.append(risk_level)
            
            query += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            return [self._row_to_operation(row) for row in rows]
    
    def _row_to_operation(self, row: sqlite3.Row) -> Operation:
        """将数据库行转换为 Operation 对象"""
        return Operation(
            id=row["id"],
            timestamp=datetime.fromisoformat(row["timestamp"]),
            operation_type=row["operation_type"],
            agent_name=row["agent_name"],
            description=row["description"],
            path=row["path"],
            url=row["url"],
            command=row["command"],
            tool_name=row["tool_name"],
            metadata=json.loads(row["metadata"]) if row["metadata"] else {},
            risk_score=row["risk_score"],
            risk_level=RiskLevel(row["risk_level"]),
            status=row["status"],
            response_time_ms=row["response_time_ms"],
        )
    
    def get_alerts(
        self,
        status: Optional[str] = None,
        risk_level: Optional[RiskLevel] = None,
        limit: int = 100,
    ) -> List[Alert]:
        """查询告警记录"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            query = "SELECT * FROM alerts WHERE 1=1"
            params = []
            
            if status:
                query += " AND status = ?"
                params.append(status)
            
            if risk_level:
                query += " AND risk_level = ?"
                params.append(risk_level)
            
            query += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            return [self._row_to_alert(row) for row in rows]
    
    def _row_to_alert(self, row: sqlite3.Row) -> Alert:
        """将数据库行转换为 Alert 对象"""
        return Alert(
            id=row["id"],
            timestamp=datetime.fromisoformat(row["timestamp"]),
            operation_id=row["operation_id"],
            risk_level=RiskLevel(row["risk_level"]),
            message=row["message"],
            details=json.loads(row["details"]) if row["details"] else {},
            status=row["status"],
            handled_by=row["handled_by"],
            handled_at=datetime.fromisoformat(row["handled_at"]) if row["handled_at"] else None,
            notes=row["notes"],
        )
    
    def update_alert_status(self, alert_id: str, status: str, handled_by: Optional[str] = None):
        """更新告警状态"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE alerts 
                SET status = ?, handled_by = ?, handled_at = ?
                WHERE id = ?
            """, (status, handled_by, datetime.now().isoformat(), alert_id))
            
            conn.commit()
        
        logger.info("Alert status updated", alert_id=alert_id, status=status)
    
    def get_statistics(self, hours: int = 24) -> dict:
        """获取统计信息"""
        start_time = datetime.now() - timedelta(hours=hours)
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # 总操作数
            cursor.execute(
                "SELECT COUNT(*) FROM operations WHERE timestamp >= ?",
                (start_time.isoformat(),)
            )
            total_ops = cursor.fetchone()[0]
            
            # 被阻止的操作数
            cursor.execute(
                "SELECT COUNT(*) FROM operations WHERE timestamp >= ? AND status = 'blocked'",
                (start_time.isoformat(),)
            )
            blocked_ops = cursor.fetchone()[0]
            
            # 告警数
            cursor.execute(
                "SELECT COUNT(*) FROM alerts WHERE timestamp >= ?",
                (start_time.isoformat(),)
            )
            total_alerts = cursor.fetchone()[0]
            
            # 风险分布
            cursor.execute("""
                SELECT risk_level, COUNT(*) as count 
                FROM operations 
                WHERE timestamp >= ?
                GROUP BY risk_level
            """, (start_time.isoformat(),))
            risk_dist = {row["risk_level"]: row["count"] for row in cursor.fetchall()}
            
            return {
                "total_operations": total_ops,
                "blocked_operations": blocked_ops,
                "total_alerts": total_alerts,
                "risk_distribution": risk_dist,
            }
    
    def generate_audit_report(
        self,
        start_time: datetime,
        end_time: datetime,
    ) -> AuditReport:
        """生成审计报告"""
        operations = self.get_operations(start_time=start_time, end_time=end_time, limit=10000)
        alerts = self.get_alerts(limit=1000)
        stats = self.get_statistics()
        
        report = AuditReport(
            start_time=start_time,
            end_time=end_time,
            total_operations=stats["total_operations"],
            blocked_operations=stats["blocked_operations"],
            alerts_generated=stats["total_alerts"],
            risk_distribution=stats["risk_distribution"],
            operations=operations,
            alerts=alerts,
            recommendations=self._generate_recommendations(operations, alerts),
        )
        
        return report
    
    def _generate_recommendations(
        self,
        operations: List[Operation],
        alerts: List[Alert],
    ) -> List[str]:
        """生成安全建议"""
        recommendations = []
        
        # 分析高风险操作
        high_risk = [op for op in operations if op.risk_level in ["high", "critical"]]
        if len(high_risk) > 10:
            recommendations.append(
                f"检测到 {len(high_risk)} 次高风险操作，建议审查相关 Agent 的权限配置"
            )
        
        # 分析告警类型
        critical_alerts = [a for a in alerts if a.risk_level == "critical"]
        if critical_alerts:
            recommendations.append(
                f"发现 {len(critical_alerts)} 次严重告警，建议立即处理"
            )
        
        # 分析频繁被阻止的操作
        blocked = [op for op in operations if op.status == "blocked"]
        if len(blocked) > 5:
            recommendations.append(
                f"{len(blocked)} 次操作被阻止，建议检查规则配置是否过于严格"
            )
        
        if not recommendations:
            recommendations.append("系统运行正常，无需特别关注")
        
        return recommendations
