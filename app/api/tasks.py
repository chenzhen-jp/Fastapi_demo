# coding=utf-8
# app/api/tasks.py (完整重构)
"""
任务管理API模块
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any

from ..models.task_models import TaskCreate, TaskUpdate, TaskResponse
from ..repositories.task_repository import task_repository

router = APIRouter()

# API端点实现

@router.get("/tasks", response_model=Dict[str, Any])
async def get_tasks():
    """获取所有任务"""
    result = task_repository.get_all_tasks()
    print( result)  # 如果数据库连接失败，返回模拟数据
    if not result['success'] and '数据库连接失败' in result['message']:
        mock_tasks = [
            {
                "id": 1,
                "plan_id": 0,
                "task_id": 1,
                "task_name": "测试任务",
                "plan_type": "巡检",
                "area_name": "测试区域",
                "execution_device": "无人机001",
                "pc_mac": "00:11:22:33:44:55",
                "project_id": "PROJ001",
                "project_name": "测试项目",
                "start_time": "2023-01-01 10:00",
                "end_time": "2023-01-01 12:00",
                "polygon_coordinates": [],
                "task_types": ["图像采集"],
                "remarks": "这是一个测试任务",
                "status": "待执行",
                "statistic_period": "1小时"
            }
        ]
        return {
            'success': True,
            'data': mock_tasks,
            'source': 'mock'
        }
    
    return result

@router.post("/tasks", response_model=Dict[str, Any])
async def save_task(task: TaskCreate):
    """保存任务"""
    result = task_repository.create_task(task.dict())
    return result

@router.get("/tasks/{task_id}", response_model=Dict[str, Any])
async def get_task(task_id: int):
    """获取单个任务详情"""
    result = task_repository.get_task_by_id(task_id)
    
    # 如果数据库连接失败，返回模拟数据
    if not result['success'] and '数据库连接失败' in result['message']:
        mock_task = {
            "id": task_id,
            "plan_id": 0,
            "task_name": "测试任务",
            "plan_type": "巡检",
            "area_name": "测试区域",
            "execution_device": "无人机001",
            "pc_mac": "00:11:22:33:44:55",
            "project_id": "PROJ001",
            "project_name": "测试项目",
            "start_time": "2023-01-01 10:00",
            "end_time": "2023-01-01 12:00",
            "polygon_coordinates": [],
            "task_types": ["图像采集"],
            "remarks": "这是一个测试任务",
            "status": "待执行"
        }
        return {
            'success': True,
            'data': mock_task,
            'source': 'mock'
        }
        
    if not result['success'] and '未找到指定任务' in result['message']:
        raise HTTPException(status_code=404, detail="未找到指定任务")
        
    return result

@router.put("/tasks/{task_id}", response_model=Dict[str, Any])
async def update_task(task_id: int, task: TaskUpdate):
    """更新任务"""
    result = task_repository.update_task(task_id, task.dict())
    return result

@router.delete("/tasks/{task_id}", response_model=Dict[str, Any])
async def delete_task(task_id: int):
    """删除任务"""
    result = task_repository.delete_task(task_id)
    return result

@router.post("/tasks/{task_id}/start", response_model=Dict[str, Any])
async def start_task(task_id: int):
    """启动任务"""
    result = task_repository.start_task(task_id)
    return result
@router.get("/tasks_list", response_model=Dict[str, Any])
async def get_tasks_list():
    """获取外部数据库的任务列表"""
    result = task_repository.get_all_tasks_list()
    return result
@router.get("/tasks_list/{task_id}", response_model=Dict[str, Any])
async def get_tasks_list_by_id(task_id: str):
    """获取外部数据库的任务列表"""
    # 尝试将task_id转换为整数，如果失败则保持为字符串
    try:
        task_id_int = int(task_id)
        result = task_repository.get_tasks_list_by_id(task_id_int)
    except ValueError:
        # 如果task_id不是数字，则在repository中需要特殊处理
        result = task_repository.get_tasks_list_by_string_id(task_id)
    return result
