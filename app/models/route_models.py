# coding=utf-8
"""
航线管理数据模型模块
定义与航线相关的Pydantic数据模型
"""

from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class RouteBase(BaseModel):
    """航线基础数据模型"""
    name: str
    drone_id: str
    waypoints: List[Dict[str, float]]
    options: Optional[Dict[str, Any]] = {}


class RouteCreate(RouteBase):
    """创建航线的数据模型"""
    pass


class RouteUpdate(RouteBase):
    """更新航线的数据模型"""
    pass


class RouteResponse(RouteBase):
    """航线响应的数据模型"""
    id: int