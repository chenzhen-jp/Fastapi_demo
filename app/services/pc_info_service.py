# coding=utf-8
"""
PC信息业务逻辑服务模块
处理PC信息相关的业务逻辑，与API控制器分离
"""

from typing import Dict, Any, List
from ..repositories.pc_info_repository import pc_info_repository
import logging

logger = logging.getLogger(__name__)


class PCInfoService:
    """PC信息服务类，处理PC信息相关业务逻辑"""

    @staticmethod
    def get_all_pc_info() -> Dict[str, Any]:
        """
        获取所有PC信息
        
        Returns:
            Dict[str, Any]: PC信息列表数据
        """
        try:
            return pc_info_repository.get_all_pc_info()
        except Exception as e:
            logger.error(f"获取PC信息列表时发生错误: {e}")
            return {
                'success': False,
                'message': f'获取PC信息列表时发生错误: {str(e)}'
            }

    @staticmethod
    def get_pc_info_by_id(pc_id: int) -> Dict[str, Any]:
        """
        根据ID获取PC信息
        
        Args:
            pc_id (int): PC信息ID
            
        Returns:
            Dict[str, Any]: PC信息详情
        """
        try:
            return pc_info_repository.get_pc_info_by_id(pc_id)
        except Exception as e:
            logger.error(f"获取PC信息详情时发生错误: {e}")
            return {
                'success': False,
                'message': f'获取PC信息详情时发生错误: {str(e)}'
            }

    @staticmethod
    def create_pc_info(pc_info_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建新PC信息
        
        Args:
            pc_info_data (Dict[str, Any]): PC信息数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        try:
            return pc_info_repository.create_pc_info(pc_info_data)
        except Exception as e:
            logger.error(f"创建PC信息时发生错误: {e}")
            return {
                'success': False,
                'message': f'创建PC信息时发生错误: {str(e)}'
            }

    @staticmethod
    def update_pc_info(pc_id: int, pc_info_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新PC信息
        
        Args:
            pc_id (int): PC信息ID
            pc_info_data (Dict[str, Any]): PC信息数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        try:
            return pc_info_repository.update_pc_info(pc_id, pc_info_data)
        except Exception as e:
            logger.error(f"更新PC信息时发生错误: {e}")
            return {
                'success': False,
                'message': f'更新PC信息时发生错误: {str(e)}'
            }

    @staticmethod
    def delete_pc_info(pc_id: int) -> Dict[str, Any]:
        """
        删除PC信息
        
        Args:
            pc_id (int): PC信息ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        try:
            return pc_info_repository.delete_pc_info(pc_id)
        except Exception as e:
            logger.error(f"删除PC信息时发生错误: {e}")
            return {
                'success': False,
                'message': f'删除PC信息时发生错误: {str(e)}'
            }


# 全局PC信息服务实例
pc_info_service = PCInfoService()