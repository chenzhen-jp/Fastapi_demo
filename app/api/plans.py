# coding=utf-8
# app/api/plans.py (完整重构)
"""
计划管理API模块
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import json
import logging
from datetime import datetime

from ..models.database import get_local_db_connection
from ..models.plan_models import PlanCreate, PlanUpdate, PlanResponse
from ..repositories.plan_repository import plan_repository

router = APIRouter()
logger = logging.getLogger(__name__)

# API端点实现


@router.get("/plans", response_model=Dict[str, Any])
async def get_plans():
    """获取所有计划"""
    result = plan_repository.get_all_plans()
    
    # 如果数据库连接失败，返回模拟数据
    if not result['success'] and ('数据库连接失败' in result.get('error', '') or '数据库连接失败' in result.get('message', '')):
        mock_plans = [
            {
                "id": 1,
                "plan_name": "测试计划",
                "plan_type": "巡检",
                "area_name": "测试区域",
                "execution_device": "无人机001",
                "pc_mac": "00:11:22:33:44:55",
                "project_id": "PROJ001",
                "project_name": "测试项目",
                "start_time": "2023-01-01 10:00",
                "end_time": "2023-01-01 12:00",
                "statistic_period": "天",
                "polygon_coordinates": [],
                "task_types": ["图像采集"],
                "remark": "这是一个测试计划",
                "status": "待执行"
            }
        ]
        return {
            'success': True,
            'data': mock_plans,
            'source': 'mock'
        }
    
    return result

@router.post("/plans", response_model=Dict[str, Any])
async def save_plan(plan: PlanCreate):
    """保存计划，并根据统计周期拆分成多个子任务"""
    logger.info("接收到保存计划的请求: %s", plan)
    result = plan_repository.create_plan(plan.dict())
    logger.info("保存计划的结果: %s", result)
    return result

@router.get("/plans/{plan_id}", response_model=Dict[str, Any])
async def get_plan(plan_id: int):
    """获取单个计划详情"""
    result = plan_repository.get_plan_by_id(plan_id)
    
    # 如果数据库连接失败，返回模拟数据
    if not result['success'] and ('数据库连接失败' in result.get('error', '') or '数据库连接失败' in result.get('message', '')):
        mock_plan = {
            "id": plan_id,
            "plan_name": "测试计划",
            "plan_type": "巡检",
            "area_name": "测试区域",
            "execution_device": "无人机001",
            "pc_mac": "00:11:22:33:44:55",
            "project_id": "PROJ001",
            "project_name": "测试项目",
            "start_time": "2023-01-01 10:00",
            "end_time": "2023-01-01 12:00",
            "statistic_period": "天",
            "polygon_coordinates": [],
            "task_types": ["图像采集"],
            "remark": "这是一个测试计划",
            "status": "待执行"
        }
        return {
            'success': True,
            'data': mock_plan,
            'source': 'mock'
        }
        
    if not result['success'] and ('未找到指定计划' in result.get('error', '') or '未找到指定计划' in result.get('message', '')):
        raise HTTPException(status_code=404, detail="未找到指定计划")
        
    return result

@router.put("/plans/{plan_id}", response_model=Dict[str, Any])
async def update_plan(plan_id: int, plan: PlanUpdate):
    """更新计划"""
    result = plan_repository.update_plan(plan_id, plan.dict())
    return result

@router.delete("/plans/{plan_id}", response_model=Dict[str, Any])
async def delete_plan(plan_id: int):
    """删除计划"""
    result = plan_repository.delete_plan(plan_id)
    return result