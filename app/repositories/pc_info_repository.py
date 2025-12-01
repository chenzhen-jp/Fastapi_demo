# coding=utf-8
"""
PC信息数据访问层模块
处理PC信息相关的数据库操作
"""

import logging
from typing import List, Dict, Any, Optional

from ..models.database import get_local_db_connection, get_external_db_connection

logger = logging.getLogger(__name__)


class PCInfoRepository:
    """PC信息服务类，处理PC信息相关的数据库操作"""

    @staticmethod
    def get_all_pc_info() -> Dict[str, Any]:
        """
        获取所有PC信息
        
        Returns:
            Dict[str, Any]: PC信息列表数据
        """
        # 尝试外部数据库连接
        external_connection = get_external_db_connection()
        if external_connection is not None:
            try:
                with external_connection.cursor() as cursor:
                    cursor.execute("SELECT * FROM pc_info")
                    pc_info_list = cursor.fetchall()

                external_connection.close()
                return {
                    'success': True,
                    'data': pc_info_list,
                    'source': 'external'
                }
            except Exception as e:
                logger.error(f"从外部数据库获取PC信息列表失败: {e}")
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
                cursor.execute("SELECT * FROM pc_info")
                pc_info_list = cursor.fetchall()
            connection.close()

            return {
                'success': True,
                'data': pc_info_list,
                'source': 'local'
            }
        except Exception as e:
            logger.error(f"获取PC信息列表失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取PC信息列表失败: {str(e)}'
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
        # 尝试外部数据库连接
        external_connection = get_external_db_connection()
        if external_connection is not None:
            try:
                with external_connection.cursor() as cursor:
                    cursor.execute("SELECT * FROM pc_info WHERE id = %s", (pc_id,))
                    pc_info = cursor.fetchone()

                    if pc_info:
                        external_connection.close()
                        return {
                            'success': True,
                            'data': pc_info,
                            'source': 'external'
                        }
                external_connection.close()
            except Exception as e:
                logger.error(f"从外部数据库获取PC信息详情失败: {e}")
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
                cursor.execute("SELECT * FROM pc_info WHERE id = %s", (pc_id,))
                pc_info = cursor.fetchone()

                if not pc_info:
                    connection.close()
                    return {
                        'success': False,
                        'message': '未找到指定PC信息'
                    }
            connection.close()

            return {
                'success': True,
                'data': pc_info,
                'source': 'local'
            }
        except Exception as e:
            logger.error(f"获取PC信息详情失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取PC信息详情失败: {str(e)}'
            }

    @staticmethod
    def create_pc_info(pc_info_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建PC信息
        
        Args:
            pc_info_data (Dict[str, Any]): PC信息数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        external_connection = get_external_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
        if connection is None:
            logger.warning("数据库连接失败，无法创建PC信息")
            return {
                'success': False,
                'message': '数据库连接失败，无法创建PC信息'
            }

        try:
            with connection.cursor() as cursor:
                sql = """
                INSERT INTO pc_info 
                (ip_address, mac_address, hostname, os_version, cpu_info, memory_info, disk_info, status)
                VALUES 
                (%(ip_address)s, %(mac_address)s, %(hostname)s, %(os_version)s, %(cpu_info)s, %(memory_info)s, %(disk_info)s, %(status)s)
                """
                cursor.execute(sql, pc_info_data)
                pc_id = cursor.lastrowid

            connection.commit()
            connection.close()

            return {
                'success': True,
                'data': {
                    'id': pc_id
                }
            }
        except Exception as e:
            logger.error(f"创建PC信息出错: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'创建PC信息失败: {str(e)}'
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
        external_connection = get_external_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
        if connection is None:
            logger.warning("数据库连接失败，无法更新PC信息")
            return {
                'success': False,
                'message': '数据库连接失败，无法更新PC信息'
            }

        try:
            with connection.cursor() as cursor:
                update_fields = {k: v for k, v in pc_info_data.items() if k != 'id'}
                if not update_fields:
                    connection.close()
                    return {
                        'success': False,
                        'message': '没有需要更新的字段'
                    }

                valid_fields = {k: v for k, v in update_fields.items() if k in [
                    'ip_address', 'mac_address', 'hostname', 'os_version', 'cpu_info', 'memory_info', 'disk_info', 'status'
                ]}

                set_clause = ", ".join([f"{key} = %({key})s" for key in valid_fields.keys()])
                sql = f"UPDATE pc_info SET {set_clause} WHERE id = %(id)s"
                update_fields['id'] = pc_id

                cursor.execute(sql, update_fields)
            connection.close()

            return {
                'success': True,
                'message': 'PC信息更新成功'
            }
        except Exception as e:
            logger.error(f"更新PC信息失败: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'更新PC信息失败: {str(e)}'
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
        external_connection = get_external_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
        if connection is None:
            logger.warning("数据库连接失败，无法删除PC信息")
            return {
                'success': False,
                'message': '数据库连接失败，无法删除PC信息'
            }

        try:
            with connection.cursor() as cursor:
                sql = "DELETE FROM pc_info WHERE id = %s"
                cursor.execute(sql, (pc_id,))
            connection.close()

            return {
                'success': True,
                'message': 'PC信息删除成功'
            }
        except Exception as e:
            logger.error(f"删除PC信息失败: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'删除PC信息失败: {str(e)}'
            }


# 全局PC信息仓库实例
pc_info_repository = PCInfoRepository()