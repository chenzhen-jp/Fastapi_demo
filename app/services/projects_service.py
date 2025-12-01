# coding=utf-8
"""
项目业务逻辑服务模块
处理项目相关的业务逻辑，与API控制器分离
"""

from typing import Dict, Any, List
from ..repositories.projects_repository import project_repository
import logging

logger = logging.getLogger(__name__)


class ProjectService:
    """项目服务类，处理项目相关业务逻辑"""

    @staticmethod
    def get_all_projects() -> Dict[str, Any]:
        """
        获取所有项目信息
        
        Returns:
            Dict[str, Any]: 项目列表数据
        """
        try:
            return project_repository.get_all_projects()
        except Exception as e:
            logger.error(f"获取项目列表时发生错误: {e}")
            return {
                'success': False,
                'message': f'获取项目列表时发生错误: {str(e)}'
            }

    @staticmethod
    def get_project_by_id(project_id: int) -> Dict[str, Any]:
        """
        根据ID获取项目信息
        
        Args:
            project_id (int): 项目ID
            
        Returns:
            Dict[str, Any]: 项目详情
        """
        try:
            return project_repository.get_project_by_id(project_id)
        except Exception as e:
            logger.error(f"获取项目详情时发生错误: {e}")
            return {
                'success': False,
                'message': f'获取项目详情时发生错误: {str(e)}'
            }

    @staticmethod
    def create_project(project_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建新项目
        
        Args:
            project_data (Dict[str, Any]): 项目数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        try:
            return project_repository.create_project(project_data)
        except Exception as e:
            logger.error(f"创建项目时发生错误: {e}")
            return {
                'success': False,
                'message': f'创建项目时发生错误: {str(e)}'
            }

    @staticmethod
    def update_project(project_id: int, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新项目
        
        Args:
            project_id (int): 项目ID
            project_data (Dict[str, Any]): 项目数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        try:
            return project_repository.update_project(project_id, project_data)
        except Exception as e:
            logger.error(f"更新项目时发生错误: {e}")
            return {
                'success': False,
                'message': f'更新项目时发生错误: {str(e)}'
            }

    @staticmethod
    def delete_project(project_id: int) -> Dict[str, Any]:
        """
        删除项目
        
        Args:
            project_id (int): 项目ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        try:
            return project_repository.delete_project(project_id)
        except Exception as e:
            logger.error(f"删除项目时发生错误: {e}")
            return {
                'success': False,
                'message': f'删除项目时发生错误: {str(e)}'
            }


# 全局项目服务实例
project_service = ProjectService()