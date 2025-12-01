# coding=utf-8
"""
设备业务逻辑服务模块
处理设备相关的业务逻辑，与API控制器分离
"""

from typing import Dict, Any, List, Optional
from ..models.database import get_local_db_connection, get_external_db_connection
from ..repositories.device_repository import device_repository
import logging
import pymysql

logger = logging.getLogger(__name__)


class DeviceService:
    """设备服务类，处理设备相关业务逻辑"""

    @staticmethod
    def get_all_devices() -> Dict[str, Any]:
        """
        获取所有设备信息
        
        Returns:
            Dict[str, Any]: 设备列表数据
        """
        return device_repository.get_all_devices()

    @staticmethod
    def create_device(device_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建新设备
        
        Args:
            device_data (Dict[str, Any]): 设备数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        return device_repository.create_device(device_data)

    @staticmethod
    def get_device_by_id(airport_id: str) -> Dict[str, Any]:
        """
        根据ID获取设备信息
        
        Args:
            airport_id (str): 机场ID
            
        Returns:
            Dict[str, Any]: 设备详情
        """
        return device_repository.get_device_by_id(airport_id)

    @staticmethod
    def update_device(airport_id: str, device_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新设备信息
        
        Args:
            airport_id (str): 机场ID
            device_data (Dict[str, Any]): 设备数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        return device_repository.update_device(airport_id, device_data)

    @staticmethod
    def delete_device(airport_id: str) -> Dict[str, Any]:
        """
        删除设备信息
        
        Args:
            airport_id (str): 机场ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        return device_repository.delete_device(airport_id)

    @staticmethod
    def delete_devices_batch(airport_ids: List[str]) -> Dict[str, Any]:
        """
        批量删除设备信息
        
        Args:
            airport_ids (List[str]): 机场ID列表
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        return device_repository.delete_devices_batch(airport_ids)

    @staticmethod
    def get_online_devices() -> Dict[str, Any]:
        """
        获取在线设备信息
        
        Returns:
            Dict[str, Any]: 在线设备列表
        """
        return device_repository.get_online_devices()

    @staticmethod
    def get_device_list() -> Dict[str, Any]:
        """
        获取设备列表
        
        Returns:
            Dict[str, Any]: 设备列表数据
        """
        return device_repository.get_device_list()

    @staticmethod
    def create_device_info(device_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建设备信息
        
        Args:
            device_data (Dict[str, Any]): 设备数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        return device_repository.create_device_info(device_data)

    @staticmethod
    def update_device_info(device_id: int, device_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新设备信息
        
        Args:
            device_id (int): 设备ID
            device_data (Dict[str, Any]): 设备数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        return device_repository.update_device_info(device_id, device_data)

    @staticmethod
    def delete_device_info(device_id: int) -> Dict[str, Any]:
        """
        删除设备信息
        
        Args:
            device_id (int): 设备ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        return device_repository.delete_device_info(device_id)

    @staticmethod
    def delete_device_list_batch(device_ids: List[int]) -> Dict[str, Any]:
        """
        批量删除设备信息
        
        Args:
            device_ids (List[int]): 设备ID列表
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        return device_repository.delete_device_list_batch(device_ids)


# 全局设备服务实例
device_service = DeviceService()