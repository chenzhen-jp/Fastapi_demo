# coding=utf-8
"""
报告业务逻辑服务模块
处理报告相关的业务逻辑，与API控制器分离
"""

from typing import Dict, Any, List
from ..repositories.report_repository import report_repository
import logging

logger = logging.getLogger(__name__)


class ReportService:
    """报告服务类，处理报告相关业务逻辑"""

    @staticmethod
    def get_all_reports() -> Dict[str, Any]:
        """
        获取所有报告信息
        
        Returns:
            Dict[str, Any]: 报告列表数据
        """
        try:
            return report_repository.get_all_reports()
        except Exception as e:
            logger.error(f"获取报告列表时发生错误: {e}")
            return {
                'success': False,
                'message': f'获取报告列表时发生错误: {str(e)}'
            }

    @staticmethod
    def get_report_by_id(report_id: int) -> Dict[str, Any]:
        """
        根据ID获取报告信息
        
        Args:
            report_id (int): 报告ID
            
        Returns:
            Dict[str, Any]: 报告详情
        """
        try:
            return report_repository.get_report_by_id(report_id)
        except Exception as e:
            logger.error(f"获取报告详情时发生错误: {e}")
            return {
                'success': False,
                'message': f'获取报告详情时发生错误: {str(e)}'
            }

    @staticmethod
    def create_report(report_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建新报告
        
        Args:
            report_data (Dict[str, Any]): 报告数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        try:
            return report_repository.create_report(report_data)
        except Exception as e:
            logger.error(f"创建报告时发生错误: {e}")
            return {
                'success': False,
                'message': f'创建报告时发生错误: {str(e)}'
            }

    @staticmethod
    def update_report(report_id: int, report_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新报告
        
        Args:
            report_id (int): 报告ID
            report_data (Dict[str, Any]): 报告数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        try:
            return report_repository.update_report(report_id, report_data)
        except Exception as e:
            logger.error(f"更新报告时发生错误: {e}")
            return {
                'success': False,
                'message': f'更新报告时发生错误: {str(e)}'
            }

    @staticmethod
    def delete_report(report_id: int) -> Dict[str, Any]:
        """
        删除报告
        
        Args:
            report_id (int): 报告ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        try:
            return report_repository.delete_report(report_id)
        except Exception as e:
            logger.error(f"删除报告时发生错误: {e}")
            return {
                'success': False,
                'message': f'删除报告时发生错误: {str(e)}'
            }


# 全局报告服务实例
report_service = ReportService()