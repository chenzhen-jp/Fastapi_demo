# coding=utf-8
"""
航线业务逻辑服务模块
处理航线相关的业务逻辑，与API控制器分离
"""

from typing import Dict, Any, List, Optional
from ..repositories.route_repository import route_repository
import logging

logger = logging.getLogger(__name__)


class RouteService:
    """航线服务类，处理航线相关业务逻辑"""

    @staticmethod
    def get_all_routes() -> Dict[str, Any]:
        """
        获取所有航线信息
        
        Returns:
            Dict[str, Any]: 航线列表数据
        """
        try:
            return route_repository.get_all_routes()
        except Exception as e:
            logger.error(f"获取航线列表时发生错误: {e}")
            return {
                'success': False,
                'message': f'获取航线列表时发生错误: {str(e)}'
            }

    @staticmethod
    def create_route(route_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建新航线
        
        Args:
            route_data (Dict[str, Any]): 航线数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        try:
            return route_repository.create_route(route_data)
        except Exception as e:
            logger.error(f"创建航线时发生错误: {e}")
            return {
                'success': False,
                'message': f'创建航线时发生错误: {str(e)}'
            }

    @staticmethod
    def get_route_by_id(route_id: int) -> Dict[str, Any]:
        """
        根据ID获取航线信息
        
        Args:
            route_id (int): 航线ID
            
        Returns:
            Dict[str, Any]: 航线详情
        """
        try:
            return route_repository.get_route_by_id(route_id)
        except Exception as e:
            logger.error(f"获取航线详情时发生错误: {e}")
            return {
                'success': False,
                'message': f'获取航线详情时发生错误: {str(e)}'
            }

    @staticmethod
    def update_route(route_id: int, route_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新航线信息
        
        Args:
            route_id (int): 航线ID
            route_data (Dict[str, Any]): 航线数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        try:
            return route_repository.update_route(route_id, route_data)
        except Exception as e:
            logger.error(f"更新航线时发生错误: {e}")
            return {
                'success': False,
                'message': f'更新航线时发生错误: {str(e)}'
            }

    @staticmethod
    def delete_route(route_id: int) -> Dict[str, Any]:
        """
        删除航线信息
        
        Args:
            route_id (int): 航线ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        try:
            return route_repository.delete_route(route_id)
        except Exception as e:
            logger.error(f"删除航线时发生错误: {e}")
            return {
                'success': False,
                'message': f'删除航线时发生错误: {str(e)}'
            }

    @staticmethod
    def delete_routes_batch(route_ids: List[int]) -> Dict[str, Any]:
        """
        批量删除航线信息
        
        Args:
            route_ids (List[int]): 航线ID列表
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        try:
            return route_repository.delete_routes_batch(route_ids)
        except Exception as e:
            logger.error(f"批量删除航线时发生错误: {e}")
            return {
                'success': False,
                'message': f'批量删除航线时发生错误: {str(e)}'
            }

    @staticmethod
    def get_route_files() -> Dict[str, Any]:
        """
        获取航线文件列表
        
        Returns:
            Dict[str, Any]: 航线文件列表数据
        """
        try:
            return route_repository.get_route_files()
        except Exception as e:
            logger.error(f"获取航线文件列表时发生错误: {e}")
            return {
                'success': False,
                'message': f'获取航线文件列表时发生错误: {str(e)}'
            }

    @staticmethod
    def get_route_file_by_id(file_id: int) -> Dict[str, Any]:
        """
        根据ID获取航线文件
        
        Args:
            file_id (int): 航线文件ID
            
        Returns:
            Dict[str, Any]: 航线文件详情
        """
        try:
            return route_repository.get_route_file_by_id(file_id)
        except Exception as e:
            logger.error(f"获取航线文件详情时发生错误: {e}")
            return {
                'success': False,
                'message': f'获取航线文件详情时发生错误: {str(e)}'
            }

    @staticmethod
    def create_route_file(file_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建航线文件
        
        Args:
            file_data (Dict[str, Any]): 航线文件数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        try:
            return route_repository.create_route_file(file_data)
        except Exception as e:
            logger.error(f"创建航线文件时发生错误: {e}")
            return {
                'success': False,
                'message': f'创建航线文件时发生错误: {str(e)}'
            }

    @staticmethod
    def update_route_file(file_id: int, file_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新航线文件
        
        Args:
            file_id (int): 航线文件ID
            file_data (Dict[str, Any]): 航线文件数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        try:
            return route_repository.update_route_file(file_id, file_data)
        except Exception as e:
            logger.error(f"更新航线文件时发生错误: {e}")
            return {
                'success': False,
                'message': f'更新航线文件时发生错误: {str(e)}'
            }

    @staticmethod
    def delete_route_file(file_id: int) -> Dict[str, Any]:
        """
        删除航线文件
        
        Args:
            file_id (int): 航线文件ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        try:
            return route_repository.delete_route_file(file_id)
        except Exception as e:
            logger.error(f"删除航线文件时发生错误: {e}")
            return {
                'success': False,
                'message': f'删除航线文件时发生错误: {str(e)}'
            }

    @staticmethod
    def delete_route_files_batch(file_ids: List[int]) -> Dict[str, Any]:
        """
        批量删除航线文件
        
        Args:
            file_ids (List[int]): 航线文件ID列表
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        try:
            return route_repository.delete_route_files_batch(file_ids)
        except Exception as e:
            logger.error(f"批量删除航线文件时发生错误: {e}")
            return {
                'success': False,
                'message': f'批量删除航线文件时发生错误: {str(e)}'
            }
            
    @staticmethod
    def get_latest_routes(drone_id: Optional[str] = None, drone_ids: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        从route_file目录获取最新航线数据，支持按无人机ID生成航线
        
        Args:
            drone_id (Optional[str]): 单个无人机ID
            drone_ids (Optional[List[str]]): 多个无人机ID列表
            
        Returns:
            Dict[str, Any]: 航线数据
        """
        try:
            return route_repository.get_latest_routes(drone_id, drone_ids)
        except Exception as e:
            logger.error(f"获取最新航线时发生错误: {e}")
            return {
                'success': False,
                'message': f'获取最新航线时发生错误: {str(e)}'
            }


# 全局航线服务实例
route_service = RouteService()