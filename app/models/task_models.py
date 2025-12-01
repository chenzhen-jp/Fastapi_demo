# coding=utf-8
"""
任务管理数据模型模块
定义与任务相关的Pydantic数据模型
"""

from pydantic import BaseModel
from typing import List, Optional


class TaskBase(BaseModel):
    """任务基础数据模型"""
    plan_id: Optional[int] = 0
    task_name: str
    task_id: str
    plan_type: str
    area_name: str
    execution_device: str
    pc_mac: Optional[str] = ""
    project_id: Optional[str] = "0"
    project_name: Optional[str] = ""
    start_time: str
    end_time: str
    polygon_coordinates: Optional[List[List[float]]] = []
    task_types: Optional[List[str]] = []
    remarks: Optional[str] = ""
    status: Optional[str] = "待执行"
    statistic_period: Optional[str] = ""


class TaskCreate(TaskBase):
    """创建任务的数据模型"""
    pass


class TaskUpdate(TaskBase):
    """更新任务的数据模型"""
    pass


class TaskResponse(TaskBase):
    """任务响应的数据模型"""
    id: int