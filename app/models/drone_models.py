# coding=utf-8
"""
无人机管理数据模型模块
定义与无人机相关的Pydantic数据模型
"""

from pydantic import BaseModel
from typing import List, Optional


class DroneBase(BaseModel):
    """无人机基础数据模型"""
    drone_id: str
    camera_id: Optional[str] = ""
    model: str
    image_type: Optional[str] = ""
    radius: Optional[int] = 0
    task_height_offset: Optional[float] = 0.0
    desc: Optional[str] = ""


class DroneCreate(DroneBase):
    """创建无人机的数据模型"""
    pass


class DroneUpdate(DroneBase):
    """更新无人机的数据模型"""
    pass


class DroneResponse(DroneBase):
    """无人机响应的数据模型"""
    id: int
    create_time: Optional[str] = None