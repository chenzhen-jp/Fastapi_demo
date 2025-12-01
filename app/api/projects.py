# coding=utf-8
# app/api/projects.py (完整重构)
"""
项目管理API模块
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any

from ..models.project_models import ProjectCreate, ProjectUpdate, ProjectResponse
from ..repositories.project_repository import project_repository
import logging
logger = logging.getLogger(__name__)
router = APIRouter()

# API端点实现

@router.get("/projects", response_model=Dict[str, Any])
async def get_projects():
    """获取所有项目"""
    result = project_repository.get_all_projects()
    
    # 如果数据库连接失败，返回模拟数据
    if not result['success'] and '数据库连接失败' in result['message']:
        mock_projects = [
            {
                "id": 1,
                "project_name": "测试项目",
                "project_id": "PROJ001",
                "map_name": "测试地图",
                "description": "这是一个测试项目",
                "longitude": 87.609556,
                "latitude": 44.629005
            }
        ]
        return {
            'success': True,
            'data': mock_projects,
            'source': 'mock'
        }
    
    return result

@router.post("/projects", response_model=Dict[str, Any])
async def create_project(project: ProjectCreate):
    """创建项目"""
    result = project_repository.create_project(project.dict())
    return result

@router.get("/projects/{project_id}", response_model=Dict[str, Any])
async def get_project(project_id: int):
    """获取单个项目详情"""
    result = project_repository.get_project_by_id(project_id)
    
    # 如果数据库连接失败，返回模拟数据
    if not result['success'] and '数据库连接失败' in result['message']:
        mock_project = {
            "id": project_id,
            "project_name": "测试项目",
            "project_id": "PROJ001",
            "map_name": "测试地图",
            "description": "这是一个测试项目",
            "longitude": 87.609556,
            "latitude": 44.629005
        }
        return {
            'success': True,
            'data': mock_project,
            'source': 'mock'
        }
        
    if not result['success'] and '未找到指定项目' in result['message']:
        raise HTTPException(status_code=404, detail="未找到指定项目")
        
    return result

@router.put("/projects/{project_id}", response_model=Dict[str, Any])
async def update_project(project_id: int, project: ProjectUpdate):
    """更新项目"""
    result = project_repository.update_project(project_id, project.dict())
    return result

@router.delete("/projects/{project_id}", response_model=Dict[str, Any])
async def delete_project(project_id: int):
    """删除项目"""
    result = project_repository.delete_project(project_id)
    return result
