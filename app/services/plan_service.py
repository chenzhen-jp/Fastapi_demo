# coding=utf-8
"""
计划业务逻辑服务模块
处理计划相关的业务逻辑，与API控制器分离
"""

from typing import Dict, Any, List, Optional
from ..models.database import get_local_db_connection
from ..repositories.plan_repository import plan_repository
import json
import logging

logger = logging.getLogger(__name__)


class PlanService:
    """计划服务类，处理计划相关业务逻辑"""

    @staticmethod
    def get_all_plans() -> Dict[str, Any]:
        """
        获取所有计划
        
        Returns:
            Dict[str, Any]: 计划列表数据
        """
        return plan_repository.get_all_plans()

    @staticmethod
    def create_plan(plan_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建新计划
        
        Args:
            plan_data (Dict[str, Any]): 计划数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        return plan_repository.create_plan(plan_data)

    @staticmethod
    def get_plan_by_id(plan_id: int) -> Dict[str, Any]:
        """
        根据ID获取计划
        
        Args:
            plan_id (int): 计划ID
            
        Returns:
            Dict[str, Any]: 计划详情
        """
        return plan_repository.get_plan_by_id(plan_id)

    @staticmethod
    def update_plan(plan_id: int, plan_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新计划
        
        Args:
            plan_id (int): 计划ID
            plan_data (Dict[str, Any]): 计划数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        return plan_repository.update_plan(plan_id, plan_data)

    @staticmethod
    def delete_plan(plan_id: int) -> Dict[str, Any]:
        """
        删除计划
        
        Args:
            plan_id (int): 计划ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        return plan_repository.delete_plan(plan_id)


# 全局计划服务实例
plan_service = PlanService()