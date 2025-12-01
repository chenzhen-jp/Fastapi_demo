# coding=utf-8
# app/api/drones.py (完整重构)
"""
无人机管理API模块
"""
from fastapi import APIRouter, HTTPException, Response
from typing import Dict, Any

from ..models.drone_models import DroneCreate, DroneUpdate, DroneResponse
from ..repositories.drone_repository import drone_repository
import logging
logger = logging.getLogger(__name__)
router = APIRouter()

# API端点实现

@router.get("/drones", response_model=Dict[str, Any])
async def get_drones():
    """获取所有无人机信息 - 优先从外部数据库获取实时设备信息"""
    result = drone_repository.get_all_drones()
    
    # 如果数据库连接失败，返回模拟数据
    if not result['success']:
        mock_drones = [
            {
                "id": 1,
                "drone_id": "DRONE_001",
                "camera_id": "CAM_001",
                "model": "Matrice 300 RTK",
                "image_type": "可见光",
                "radius": "5000",
                "task_height_offset": "20",
                "desc": "测试无人机"
            }
        ]
        return {
            'success': True,
            'data': mock_drones,
            'source': 'mock'
        }
    
    return result

@router.post("/drones", response_model=Dict[str, Any])
async def create_drone(drone: DroneCreate):
    """新增无人机信息"""
    result = drone_repository.create_drone(drone.dict())
    return result

@router.get("/drones/{drone_id}", response_model=Dict[str, Any])
async def get_drone(drone_id: str):
    """获取单个无人机信息 - 优先从外部数据库获取实时设备信息"""
    result = drone_repository.get_drone_by_id(drone_id)
    
    if not result['success'] and '数据库连接失败' in result['error']:
        mock_drone = {
            "id": 1,
            "drone_id": drone_id,
            "camera_id": "CAM_001",
            "model": "Matrice 300 RTK",
            "image_type": "可见光",
            "radius": 5000,
            "task_height_offset": 20,
            "desc": "测试无人机"
        }
        return {
            'success': True,
            'data': mock_drone,
            'source': 'mock'
        }
    
    return result

@router.put("/drones/{drone_id}", response_model=Dict[str, Any])
async def update_drone(drone_id: str, drone: DroneUpdate):
    """更新无人机信息"""
    result = drone_repository.update_drone(drone_id, drone.dict())
    return result

@router.delete("/drones/{drone_id}", response_model=Dict[str, Any])
async def delete_drone(drone_id: str):
    """删除无人机信息"""
    result = drone_repository.delete_drone(drone_id)
    return result
