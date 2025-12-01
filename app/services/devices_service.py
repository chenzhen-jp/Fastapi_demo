# coding=utf-8
"""
设备业务逻辑服务模块
处理设备相关的业务逻辑，与API控制器分离
"""

from typing import Dict, Any, List
from ..repositories.devices_repository import device_repository
import logging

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
        try:
            return device_repository.get_all_devices()
        except Exception as e:
            logger.error(f"获取设备列表时发生错误: {e}")
            return {
                'success': False,
                'message': f'获取设备列表时发生错误: {str(e)}'
            }

    @staticmethod
    def get_device_by_id(device_id: int) -> Dict[str, Any]:
        """
        根据ID获取设备信息
        
        Args:
            device_id (int): 设备ID
            
        Returns:
            Dict[str, Any]: 设备详情
        """
        try:
            return device_repository.get_device_by_id(device_id)
        except Exception as e:
            logger.error(f"获取设备详情时发生错误: {e}")
            return {
                'success': False,
                'message': f'获取设备详情时发生错误: {str(e)}'
            }

    @staticmethod
    def create_device(device_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建新设备
        
        Args:
            device_data (Dict[str, Any]): 设备数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        try:
            return device_repository.create_device(device_data)
        except Exception as e:
            logger.error(f"创建设备时发生错误: {e}")
            return {
                'success': False,
                'message': f'创建设备时发生错误: {str(e)}'
            }

    @staticmethod
    def update_device(device_id: int, device_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新设备
        
        Args:
            device_id (int): 设备ID
            device_data (Dict[str, Any]): 设备数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        try:
            return device_repository.update_device(device_id, device_data)
        except Exception as e:
            logger.error(f"更新设备时发生错误: {e}")
            return {
                'success': False,
                'message': f'更新设备时发生错误: {str(e)}'
            }

    @staticmethod
    def delete_device(device_id: int) -> Dict[str, Any]:
        """
        删除设备
        
        Args:
            device_id (int): 设备ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        try:
            return device_repository.delete_device(device_id)
        except Exception as e:
            logger.error(f"删除设备时发生错误: {e}")
            return {
                'success': False,
                'message': f'删除设备时发生错误: {str(e)}'
            }


# 全局设备服务实例
device_service = DeviceService()