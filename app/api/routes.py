# coding=utf-8
# app/api/routes.py
"""
航线管理API模块
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict, Any

from ..models.route_models import RouteCreate, RouteUpdate, RouteResponse
from ..services.route_service import route_service
import logging
logger = logging.getLogger(__name__)
router = APIRouter()

# API端点实现

@router.get("/routes/latest", response_model=Dict[str, Any])
async def get_latest_routes(
    drone_id: Optional[str] = Query(None), 
    drone_ids: Optional[List[str]] = Query(None)
):
    """从route_file目录获取最新航线数据，支持按无人机ID生成航线"""
    result = route_service.get_latest_routes(drone_id, drone_ids)
    return result

@router.post("/routes", response_model=Dict[str, Any])
async def create_route(route: RouteCreate):
    """创建航线"""
    result = route_service.create_route(route.dict())
    return result

@router.get("/routes/{route_id}", response_model=Dict[str, Any])
async def get_route(route_id: int):
    """获取单个航线详情"""
    result = route_service.get_route_by_id(route_id)
    
    if not result['success'] and '数据库连接失败' in result['message']:
        raise HTTPException(status_code=503, detail="数据库连接失败")
        
    if not result['success'] and '未找到指定航线' in result['message']:
        raise HTTPException(status_code=404, detail="未找到指定航线")
        
    return result

@router.put("/routes/{route_id}", response_model=Dict[str, Any])
async def update_route(route_id: int, route: RouteUpdate):
    """更新航线"""
    result = route_service.update_route(route_id, route.dict())
    return result

@router.delete("/routes/{route_id}", response_model=Dict[str, Any])
async def delete_route(route_id: int):
    """删除航线"""
    result = route_service.delete_route(route_id)
    return result
