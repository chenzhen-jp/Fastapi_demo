# coding=utf-8
"""
设备管理数据模型模块
定义与设备相关的Pydantic数据模型
"""

from pydantic import BaseModel
from typing import List, Optional


class DeviceBase(BaseModel):
    """设备基础数据模型"""
    airport_id: str
    pc_mac: str
    model: str
    drone_id: str
    desc: Optional[str] = ""
    project_id: Optional[str] = "0"
    map: Optional[str] = ""
    yukong_user: Optional[str] = ""
    yukong_password: Optional[str] = ""
    yukong_clientid: Optional[str] = ""
    yukong_url: Optional[str] = ""
    yukong_port: Optional[int] = 1883
    minio_user: Optional[str] = ""
    minio_password: Optional[str] = ""
    minio_url: Optional[str] = ""
    minio_port: Optional[int] = 9000


class DeviceCreate(DeviceBase):
    """创建设备的数据模型"""
    pass


class DeviceUpdate(DeviceBase):
    """更新设备的数据模型"""
    pass


class DeviceResponse(DeviceBase):
    """设备响应的数据模型"""
    id: int


class DeviceListCreate(BaseModel):
    """创建设备列表条目的数据模型"""
    airport_id: str
    pc_mac: str
    drone_id: str
    project_id: str
    project_name: str
    desc: str
    server_ip: str
    server_port: int


class DeviceListUpdate(BaseModel):
    """更新设备列表条目的数据模型"""
    airport_id: Optional[str] = None
    pc_mac: Optional[str] = None
    drone_id: Optional[str] = None
    project_id: Optional[str] = None
    project_name: Optional[str] = None
    desc: Optional[str] = None
    server_ip: Optional[str] = None
    server_port: Optional[int] = None


class DeviceListResponse(DeviceListCreate):
    """设备列表响应的数据模型"""
    id: int