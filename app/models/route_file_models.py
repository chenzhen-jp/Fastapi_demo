# coding=utf-8
"""
航线文件数据模型模块
定义与航线文件相关的Pydantic数据模型
"""

from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class RouteFileBase(BaseModel):
    """航线文件基础数据模型"""
    name: str
    drone_id: str
    file_path: str
    file_content: Optional[str] = ""


class RouteFileCreate(RouteFileBase):
    """创建航线文件的数据模型"""
    pass


class RouteFileUpdate(RouteFileBase):
    """更新航线文件的数据模型"""
    pass


class RouteFileResponse(RouteFileBase):
    """航线文件响应的数据模型"""
    id: int