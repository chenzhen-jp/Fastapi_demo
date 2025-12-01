# coding=utf-8
"""
任务业务逻辑服务模块
处理任务相关的业务逻辑，与API控制器分离
"""

from typing import Dict, Any, List, Optional
from ..models.database import get_local_db_connection
from ..repositories.task_repository import task_repository
import json
import logging

logger = logging.getLogger(__name__)


class TaskService:
    """任务服务类，处理任务相关业务逻辑"""

    @staticmethod
    def get_all_tasks() -> Dict[str, Any]:
        """
        获取所有任务
        
        Returns:
            Dict[str, Any]: 任务列表数据
        """
        return task_repository.get_all_tasks()

    @staticmethod
    def create_task(task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建新任务
        
        Args:
            task_data (Dict[str, Any]): 任务数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        return task_repository.create_task(task_data)

    @staticmethod
    def get_task_by_id(task_id: int) -> Dict[str, Any]:
        """
        根据ID获取任务
        
        Args:
            task_id (int): 任务ID
            
        Returns:
            Dict[str, Any]: 任务详情
        """
        return task_repository.get_task_by_id(task_id)

    @staticmethod
    def update_task(task_id: int, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新任务
        
        Args:
            task_id (int): 任务ID
            task_data (Dict[str, Any]): 任务数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        return task_repository.update_task(task_id, task_data)

    @staticmethod
    def delete_task(task_id: int) -> Dict[str, Any]:
        """
        删除任务
        
        Args:
            task_id (int): 任务ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        return task_repository.delete_task(task_id)

    @staticmethod
    def start_task(task_id: int) -> Dict[str, Any]:
        """
        启动任务
        
        Args:
            task_id (int): 任务ID
            
        Returns:
            Dict[str, Any]: 启动结果
        """
        return task_repository.start_task(task_id)


# 全局任务服务实例
task_service = TaskService()