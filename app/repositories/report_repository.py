# coding=utf-8
"""
报告数据访问层模块
处理报告相关的数据库操作
"""

import logging
from typing import List, Dict, Any, Optional

from ..models.database import get_local_db_connection, get_external_db_connection

logger = logging.getLogger(__name__)


class ReportRepository:
    """报告数据访问类"""

    @staticmethod
    def get_all_reports() -> Dict[str, Any]:
        """
        获取所有报告信息
        
        Returns:
            Dict[str, Any]: 报告列表数据
        """
        # 尝试外部数据库连接
        external_connection = get_external_db_connection()
        if external_connection is not None:
            try:
                with external_connection.cursor() as cursor:
                    cursor.execute("SELECT * FROM reports")
                    reports = cursor.fetchall()

                external_connection.close()
                return {
                    'success': True,
                    'data': reports,
                    'source': 'external'
                }
            except Exception as e:
                logger.error(f"从外部数据库获取报告列表失败: {e}")
                external_connection.close()

        # 尝试本地数据库连接
        connection = get_local_db_connection()
        if connection is None:
            return {
                'success': False,
                'message': '数据库连接失败'
            }

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM reports")
                reports = cursor.fetchall()
            connection.close()

            return {
                'success': True,
                'data': reports,
                'source': 'local'
            }
        except Exception as e:
            logger.error(f"获取报告列表失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取报告列表失败: {str(e)}'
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
        # 尝试外部数据库连接
        external_connection = get_external_db_connection()
        if external_connection is not None:
            try:
                with external_connection.cursor() as cursor:
                    cursor.execute("SELECT * FROM reports WHERE id = %s", (report_id,))
                    report = cursor.fetchone()

                    if report:
                        external_connection.close()
                        return {
                            'success': True,
                            'data': report,
                            'source': 'external'
                        }
                external_connection.close()
            except Exception as e:
                logger.error(f"从外部数据库获取报告详情失败: {e}")
                external_connection.close()

        # 尝试本地数据库连接
        connection = get_local_db_connection()
        if connection is None:
            return {
                'success': False,
                'message': '数据库连接失败'
            }

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM reports WHERE id = %s", (report_id,))
                report = cursor.fetchone()

                if not report:
                    connection.close()
                    return {
                        'success': False,
                        'message': '未找到指定报告'
                    }
            connection.close()

            return {
                'success': True,
                'data': report,
                'source': 'local'
            }
        except Exception as e:
            logger.error(f"获取报告详情失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取报告详情失败: {str(e)}'
            }

    @staticmethod
    def create_report(report_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建报告
        
        Args:
            report_data (Dict[str, Any]): 报告数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        external_connection = get_external_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
        if connection is None:
            logger.warning("数据库连接失败，无法创建报告")
            return {
                'success': False,
                'message': '数据库连接失败，无法创建报告'
            }

        try:
            with connection.cursor() as cursor:
                sql = """
                INSERT INTO reports 
                (title, content, author, created_at, updated_at)
                VALUES 
                (%(title)s, %(content)s, %(author)s, %(created_at)s, %(updated_at)s)
                """
                cursor.execute(sql, report_data)
                report_id = cursor.lastrowid

            connection.commit()
            connection.close()

            return {
                'success': True,
                'data': {
                    'id': report_id
                }
            }
        except Exception as e:
            logger.error(f"创建报告出错: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'创建报告失败: {str(e)}'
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
        external_connection = get_external_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
        if connection is None:
            logger.warning("数据库连接失败，无法更新报告")
            return {
                'success': False,
                'message': '数据库连接失败，无法更新报告'
            }

        try:
            with connection.cursor() as cursor:
                update_fields = {k: v for k, v in report_data.items() if k != 'id'}
                if not update_fields:
                    connection.close()
                    return {
                        'success': False,
                        'message': '没有需要更新的字段'
                    }

                valid_fields = {k: v for k, v in update_fields.items() if k in [
                    'title', 'content', 'author', 'created_at', 'updated_at'
                ]}

                set_clause = ", ".join([f"{key} = %({key})s" for key in valid_fields.keys()])
                sql = f"UPDATE reports SET {set_clause} WHERE id = %(id)s"
                update_fields['id'] = report_id

                cursor.execute(sql, update_fields)
            connection.close()

            return {
                'success': True,
                'message': '报告更新成功'
            }
        except Exception as e:
            logger.error(f"更新报告失败: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'更新报告失败: {str(e)}'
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
        external_connection = get_external_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
        if connection is None:
            logger.warning("数据库连接失败，无法删除报告")
            return {
                'success': False,
                'message': '数据库连接失败，无法删除报告'
            }

        try:
            with connection.cursor() as cursor:
                sql = "DELETE FROM reports WHERE id = %s"
                cursor.execute(sql, (report_id,))
            connection.close()

            return {
                'success': True,
                'message': '报告删除成功'
            }
        except Exception as e:
            logger.error(f"删除报告失败: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'删除报告失败: {str(e)}'
            }


# 全局报告仓库实例
report_repository = ReportRepository()