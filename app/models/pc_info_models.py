# coding=utf-8
"""
PC信息数据模型模块
定义与PC信息相关的Pydantic数据模型
"""

from pydantic import BaseModel
from typing import List, Optional


class PCInfoBase(BaseModel):
    """PC信息基础数据模型"""
    mac: str
    IP: Optional[str] = None
    station_mode: Optional[str] = None
    project_id: Optional[str] = "0"
    map: Optional[str] = ""
    desc: Optional[str] = ""


class PCInfoCreate(PCInfoBase):
    """创建PC信息的数据模型"""
    pass


class PCInfoUpdate(PCInfoBase):
    """更新PC信息的数据模型"""
    pass


class PCInfoResponse(PCInfoBase):
    """PC信息响应的数据模型"""
    id: int


class PCMacResponse(BaseModel):
    """PC MAC地址响应的数据模型"""
    mac: str
    desc: Optional[str] = None