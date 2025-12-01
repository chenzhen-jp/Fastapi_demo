# coding=utf-8
# app/api/devices.py (完整重构)
"""
设备管理API模块
"""
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any

from ..models.device_models import DeviceCreate, DeviceUpdate, DeviceResponse, DeviceListResponse, DeviceListCreate, DeviceListUpdate
from ..repositories.device_repository import device_repository
import logging
logger = logging.getLogger(__name__)
router = APIRouter()

# API端点实现

@router.get("/devices", response_model=Dict[str, Any])
async def get_devices():
    """获取所有设备 - 优先从外部数据库获取实时设备信息"""
    result = device_repository.get_all_devices()
    
    # 如果外部数据库连接失败，返回模拟数据
    if not result['success']:
        mock_devices = [
            {
                "id": 1,
                "airport_id": "AIRPORT_001",
                "pc_mac": "00:11:22:33:44:55",
                "model": "Matrice 300 RTK",
                "drone_id": "DRONE_001",
                "desc": "Mock device for testing",
                "project_id": "1",
                "map": "",
                "yukong_user": "user1",
                "yukong_password": "password1",
                "yukong_clientid": "client1",
                "yukong_url": "mqtt://example.com",
                "yukong_port": 1883,
                "minio_user": "minio_user",
                "minio_password": "minio_password",
                "minio_url": "http://minio.example.com",
                "minio_port": 9000
            }
        ]
        return {
            'success': True,
            'data': mock_devices,
            'source': 'mock'
        }
    
    return result

@router.post("/devices", response_model=Dict[str, Any])
async def add_device(device: DeviceCreate):
    """新增设备"""
    result = device_repository.create_device(device.dict())
    return result

@router.get("/devices/{airport_id}", response_model=Dict[str, Any])
def get_device(airport_id: str):
    """获取单个设备 - 优先从外部数据库获取实时设备信息"""
    # 特殊处理在线设备请求
    if airport_id == "online":
        # 返回一个明确的错误信息，指示用户使用正确的端点
        return {
            'success': False,
            'message': '请使用 GET /devices/online 接口获取在线设备列表',
            'redirect_suggestion': '/devices/online'
        }
    
    result = device_repository.get_device_by_id(airport_id)
    return result

@router.put("/devices/{airport_id}", response_model=Dict[str, Any])
async def update_device(airport_id: str, device: DeviceUpdate):
    """更新设备"""
    result = device_repository.update_device(airport_id, device.dict())
    return result

@router.delete("/devices/{airport_id}", response_model=Dict[str, Any])
async def delete_device(airport_id: str):
    """删除设备"""
    result = device_repository.delete_device(airport_id)
    return result

@router.delete("/devices/batch", response_model=Dict[str, Any])
async def delete_devices_batch(airport_ids: List[str]):
    """批量删除设备"""
    result = device_repository.delete_devices_batch(airport_ids)
    return result

@router.get("/devices/online/status", response_model=Dict[str, Any])
async def get_online_devices():
    """获取所有在线设备 - 优先从外部数据库获取实时在线设备信息"""
    result = device_repository.get_online_devices()
    
    # 如果外部数据库连接失败，返回模拟数据
    if not result['success']:
        mock_online_devices = [
            {
                "id": 1,
                "airport_id": "AIRPORT_001",
                "status": "online",
                "last_update": "2023-01-01 12:00:00"
            }
        ]
        return {
            'success': True,
            'data': mock_online_devices,
            'source': 'mock'
        }
    
    return result

@router.get("/device_list", response_model=Dict[str, Any])
async def get_device_list():
    """获取所有设备列表 - 从本地数据库获取"""
    result = device_repository.get_device_list()
    
    # 如果数据库连接失败，返回模拟数据
    if not result['success']:
        mock_devices = [
            {
                "id": 1,
                "airport_id": "AIRPORT_001",
                "pc_mac": "00:11:22:33:44:55",
                "drone_id": "DRONE_001",
                "project_id": "1",
                "project_name": "测试项目",
                "desc": "Mock device for testing",
                "server_ip": "192.168.1.100",
                "server_port": 8080
            }
        ]
        return {
            'success': True,
            'data': mock_devices,
            'source': 'mock'
        }
    
    return result

@router.get("/device_list/{device_id}", response_model=Dict[str, Any])
async def get_device_info(device_id: int):
    """获取单个设备信息 - 从本地数据库获取"""
    result = device_repository.get_device_info_by_id(device_id)
    
    # 如果数据库连接失败，返回模拟数据
    if not result['success']:
        mock_device = {
            "id": device_id,
            "airport_id": "AIRPORT_001",
            "pc_mac": "00:11:22:33:44:55",
            "drone_id": "DRONE_001",
            "project_id": "1",
            "project_name": "测试项目",
            "desc": "Mock device for testing",
            "server_ip": "192.168.1.100",
            "server_port": 8080
        }
        return {
            'success': True,
            'data': mock_device,
            'source': 'mock'
        }
    
    return result

@router.post("/device_list", response_model=Dict[str, Any])
async def add_device_info(device: DeviceListCreate):
    """新增设备信息到本地数据库"""
    result = device_repository.create_device_info(device.dict())
    return result

@router.put("/device_list/{device_id}", response_model=Dict[str, Any])
async def update_device_info(device_id: int, device: DeviceListUpdate):
    """更新设备信息"""
    result = device_repository.update_device_info(device_id, device.dict())
    return result

@router.delete("/device_list/{device_id}", response_model=Dict[str, Any])
async def delete_device_info(device_id: int):
    """删除设备信息"""
    result = device_repository.delete_device_info(device_id)
    return result

@router.delete("/device_list/batch", response_model=Dict[str, Any])
async def delete_device_list_batch(device_ids: List[int]):
    """批量删除设备信息"""
    result = device_repository.delete_device_list_batch(device_ids)
    return result

@router.get("/airport_ids", response_model=Dict[str, Any])
async def get_airport_ids():
    """获取所有机场ID和描述信息 - 从外部数据库获取"""
    result = device_repository.get_all_devices()
    
    # 如果成功从数据库获取数据，提取机场ID和描述信息
    if result['success'] and 'data' in result:
        airport_data = []
        for device in result['data']:
            airport_data.append({
                'airport_id': device['airport_id'],
                'desc': device.get('desc', '')
            })
        return {
            'success': True,
            'data': airport_data,
            'source': result.get('source', 'unknown')
        }
    
    # 如果数据库连接失败，返回空数据
    return {
        'success': True,
        'data': [],
        'source': 'empty'
    }