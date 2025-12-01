# coding=utf-8
"""
无人机业务逻辑服务模块
处理无人机相关的业务逻辑，与API控制器分离
"""

from typing import Dict, Any, List, Optional
from ..models.database import get_local_db_connection, get_external_db_connection
from ..repositories.drone_repository import drone_repository
import logging
import pymysql

logger = logging.getLogger(__name__)


class DroneService:
    """无人机服务类，处理无人机相关业务逻辑"""

    @staticmethod
    def get_all_drones() -> Dict[str, Any]:
        """
        获取所有无人机信息
        
        Returns:
            Dict[str, Any]: 无人机列表数据
        """
        return drone_repository.get_all_drones()

    @staticmethod
    def create_drone(drone_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建新无人机
        
        Args:
            drone_data (Dict[str, Any]): 无人机数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        return drone_repository.create_drone(drone_data)

    @staticmethod
    def get_drone_by_id(drone_id: int) -> Dict[str, Any]:
        """
        根据ID获取无人机信息
        
        Args:
            drone_id (int): 无人机ID
            
        Returns:
            Dict[str, Any]: 无人机详情
        """
        return drone_repository.get_drone_by_id(drone_id)

    @staticmethod
    def update_drone(drone_id: int, drone_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新无人机信息
        
        Args:
            drone_id (int): 无人机ID
            drone_data (Dict[str, Any]): 无人机数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        return drone_repository.update_drone(drone_id, drone_data)

    @staticmethod
    def delete_drone(drone_id: int) -> Dict[str, Any]:
        """
        删除无人机信息
        
        Args:
            drone_id (int): 无人机ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        return drone_repository.delete_drone(drone_id)


# 全局无人机服务实例
drone_service = DroneService()