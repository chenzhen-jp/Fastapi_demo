# coding=utf-8
"""
项目管理数据模型模块
定义与项目相关的Pydantic数据模型
"""

from pydantic import BaseModel
from typing import List, Optional


class ProjectBase(BaseModel):
    """项目基础数据模型"""
    project_name: str
    project_id: str
    map_name: str
    description: str
    longitude: Optional[float] = None
    latitude: Optional[float] = None


class ProjectCreate(ProjectBase):
    """创建项目的数据模型"""
    pass


class ProjectUpdate(ProjectBase):
    """更新项目的数据模型"""
    pass


class ProjectResponse(ProjectBase):
    """项目响应的数据模型"""
    id: int