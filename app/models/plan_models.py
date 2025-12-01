# coding=utf-8
"""
计划管理数据模型模块
定义与计划相关的Pydantic数据模型
"""

from pydantic import BaseModel
from typing import List, Optional


class PlanBase(BaseModel):
    """计划基础数据模型"""
    plan_name: str
    plan_type: str
    area_name: str
    execution_device: Optional[str] = ""
    pc_mac: Optional[str] = ""
    project_id: Optional[str] = "0"
    project_name: Optional[str] = ""
    start_time: str
    end_time: str
    statistic_period: Optional[str] = "天"
    polygon_coordinates: Optional[List[List[float]]] = []
    task_types: Optional[List[str]] = []
    remark: Optional[str] = ""
    status: Optional[str] = "待执行"


class PlanCreate(PlanBase):
    """创建计划的数据模型"""
    pass


class PlanUpdate(PlanBase):
    """更新计划的数据模型"""
    pass


class PlanResponse(PlanBase):
    """计划响应的数据模型"""
    id: int