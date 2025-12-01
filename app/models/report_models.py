# coding=utf-8
"""
报告数据模型模块
定义与报告相关的Pydantic数据模型
"""

from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class HealthCheckResponse(BaseModel):
    """健康检查响应的数据模型"""
    status: str
    database: str
    message: str


class ReportInfoResponse(BaseModel):
    """报告信息响应的数据模型"""
    id: int
    report_name: str
    task_id: str
    task_str: str
    create_time: str
    report: str
    project_id: str
    msg_info_id: str


class ReportSearchRequest(BaseModel):
    """报告搜索请求的数据模型"""
    task_name: Optional[str] = None
    report_type: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None