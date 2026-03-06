"""
FastAPI Web API

提供 REST API 和 Web UI
"""

from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from ..core import AgentGuard, Config, Alert, RiskLevel

app = FastAPI(
    title="AgentGuard API",
    description="AI Agent 安全监控工具",
    version="0.1.0",
)

# 全局监控实例
_guard: Optional[AgentGuard] = None


def get_guard() -> AgentGuard:
    """获取全局监控实例"""
    global _guard
    if _guard is None:
        _guard = AgentGuard()
    return _guard


# ============ API 模型 ============

class OperationResponse(BaseModel):
    id: str
    timestamp: str
    operation_type: str
    agent_name: str
    description: str
    risk_level: str
    status: str


class AlertResponse(BaseModel):
    id: str
    timestamp: str
    operation_id: str
    risk_level: str
    message: str
    status: str


class StatisticsResponse(BaseModel):
    total_operations: int
    blocked_operations: int
    total_alerts: int
    risk_distribution: dict


# ============ 路由 ============

@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "AgentGuard",
        "version": "0.1.0",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/api/statistics", response_model=StatisticsResponse)
async def get_statistics(hours: int = Query(default=24, ge=1, le=720)):
    """获取统计信息"""
    guard = get_guard()
    stats = guard.get_statistics(hours=hours)
    return StatisticsResponse(**stats)


@app.get("/api/operations", response_model=list[OperationResponse])
async def get_operations(
    hours: int = Query(default=24, ge=1, le=720),
    agent_name: Optional[str] = None,
    risk_level: Optional[str] = None,
    limit: int = Query(default=100, ge=1, le=1000),
):
    """获取操作记录"""
    guard = get_guard()
    start_time = datetime.now() - timedelta(hours=hours)
    
    operations = guard.logger.get_operations(
        start_time=start_time,
        agent_name=agent_name,
        risk_level=RiskLevel(risk_level) if risk_level else None,
        limit=limit,
    )
    
    return [
        OperationResponse(
            id=op.id,
            timestamp=op.timestamp.isoformat(),
            operation_type=op.operation_type,
            agent_name=op.agent_name,
            description=op.description,
            risk_level=op.risk_level,
            status=op.status,
        )
        for op in operations
    ]


@app.get("/api/alerts", response_model=list[AlertResponse])
async def get_alerts(
    status: Optional[str] = Query(default="new"),
    risk_level: Optional[str] = None,
    limit: int = Query(default=100, ge=1, le=1000),
):
    """获取告警记录"""
    guard = get_guard()
    
    alerts = guard.logger.get_alerts(
        status=status,
        risk_level=RiskLevel(risk_level) if risk_level else None,
        limit=limit,
    )
    
    return [
        AlertResponse(
            id=alert.id,
            timestamp=alert.timestamp.isoformat(),
            operation_id=alert.operation_id,
            risk_level=alert.risk_level,
            message=alert.message,
            status=alert.status,
        )
        for alert in alerts
    ]


@app.post("/api/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str, handled_by: Optional[str] = None):
    """确认告警"""
    guard = get_guard()
    guard.logger.update_alert_status(alert_id, "acknowledged", handled_by)
    return {"status": "success", "alert_id": alert_id}


@app.post("/api/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: str, handled_by: Optional[str] = None):
    """解决告警"""
    guard = get_guard()
    guard.logger.update_alert_status(alert_id, "resolved", handled_by)
    return {"status": "success", "alert_id": alert_id}


@app.get("/api/reports/audit")
async def generate_audit_report(
    days: int = Query(default=7, ge=1, le=30),
):
    """生成审计报告"""
    guard = get_guard()
    end_time = datetime.now()
    start_time = end_time - timedelta(days=days)
    
    report = guard.generate_report(start_time, end_time)
    
    return {
        "id": report.id,
        "start_time": report.start_time.isoformat(),
        "end_time": report.end_time.isoformat(),
        "total_operations": report.total_operations,
        "blocked_operations": report.blocked_operations,
        "alerts_generated": report.alerts_generated,
        "risk_distribution": report.risk_distribution,
        "recommendations": report.recommendations,
    }


# ============ Web UI ============

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    """仪表盘页面"""
    templates = Jinja2Templates(directory=str(Path(__file__).parent.parent / "ui" / "templates"))
    return templates.TemplateResponse("dashboard.html", {"request": {}})


@app.on_event("startup")
async def startup_event():
    """启动事件"""
    # 初始化监控实例
    get_guard()
