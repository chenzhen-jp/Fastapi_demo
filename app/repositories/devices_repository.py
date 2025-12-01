# coding=utf-8
"""
设备数据访问层模块
处理设备相关的数据库操作
"""

import logging
from typing import List, Dict, Any, Optional

from ..models.database import get_local_db_connection, get_external_db_connection

logger = logging.getLogger(__name__)


class DeviceRepository:
    """设备数据访问类"""

    @staticmethod
    def get_all_devices() -> Dict[str, Any]:
        """
        获取所有设备信息
        
        Returns:
            Dict[str, Any]: 设备列表数据
        """
        # 尝试外部数据库连接
        external_connection = get_external_db_connection()
        if external_connection is not None:
            try:
                with external_connection.cursor() as cursor:
                    cursor.execute("SELECT * FROM devices")
                    devices = cursor.fetchall()

                external_connection.close()
                return {
                    'success': True,
                    'data': devices,
                    'source': 'external'
                }
            except Exception as e:
                logger.error(f"从外部数据库获取设备列表失败: {e}")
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
                cursor.execute("SELECT * FROM devices")
                devices = cursor.fetchall()
            connection.close()

            return {
                'success': True,
                'data': devices,
                'source': 'local'
            }
        except Exception as e:
            logger.error(f"获取设备列表失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取设备列表失败: {str(e)}'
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
        # 尝试外部数据库连接
        external_connection = get_external_db_connection()
        if external_connection is not None:
            try:
                with external_connection.cursor() as cursor:
                    cursor.execute("SELECT * FROM devices WHERE id = %s", (device_id,))
                    device = cursor.fetchone()

                    if device:
                        external_connection.close()
                        return {
                            'success': True,
                            'data': device,
                            'source': 'external'
                        }
                external_connection.close()
            except Exception as e:
                logger.error(f"从外部数据库获取设备详情失败: {e}")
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
                cursor.execute("SELECT * FROM devices WHERE id = %s", (device_id,))
                device = cursor.fetchone()

                if not device:
                    connection.close()
                    return {
                        'success': False,
                        'message': '未找到指定设备'
                    }
            connection.close()

            return {
                'success': True,
                'data': device,
                'source': 'local'
            }
        except Exception as e:
            logger.error(f"获取设备详情失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取设备详情失败: {str(e)}'
            }

    @staticmethod
    def create_device(device_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建设备
        
        Args:
            device_data (Dict[str, Any]): 设备数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        external_connection = get_external_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
        if connection is None:
            logger.warning("数据库连接失败，无法创建设备")
            return {
                'success': False,
                'message': '数据库连接失败，无法创建设备'
            }

        try:
            with connection.cursor() as cursor:
                sql = """
                INSERT INTO devices 
                (name, type, status, ip_address, mac_address, created_at, updated_at)
                VALUES 
                (%(name)s, %(type)s, %(status)s, %(ip_address)s, %(mac_address)s, %(created_at)s, %(updated_at)s)
                """
                cursor.execute(sql, device_data)
                device_id = cursor.lastrowid

            connection.commit()
            connection.close()

            return {
                'success': True,
                'data': {
                    'id': device_id
                }
            }
        except Exception as e:
            logger.error(f"创建设备出错: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'创建设备失败: {str(e)}'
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
        external_connection = get_external_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
        if connection is None:
            logger.warning("数据库连接失败，无法更新设备")
            return {
                'success': False,
                'message': '数据库连接失败，无法更新设备'
            }

        try:
            with connection.cursor() as cursor:
                update_fields = {k: v for k, v in device_data.items() if k != 'id'}
                if not update_fields:
                    connection.close()
                    return {
                        'success': False,
                        'message': '没有需要更新的字段'
                    }

                valid_fields = {k: v for k, v in update_fields.items() if k in [
                    'name', 'type', 'status', 'ip_address', 'mac_address', 'created_at', 'updated_at'
                ]}

                set_clause = ", ".join([f"{key} = %({key})s" for key in valid_fields.keys()])
                sql = f"UPDATE devices SET {set_clause} WHERE id = %(id)s"
                update_fields['id'] = device_id

                cursor.execute(sql, update_fields)
            connection.close()

            return {
                'success': True,
                'message': '设备更新成功'
            }
        except Exception as e:
            logger.error(f"更新设备失败: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'更新设备失败: {str(e)}'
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
        external_connection = get_external_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
        if connection is None:
            logger.warning("数据库连接失败，无法删除设备")
            return {
                'success': False,
                'message': '数据库连接失败，无法删除设备'
            }

        try:
            with connection.cursor() as cursor:
                sql = "DELETE FROM devices WHERE id = %s"
                cursor.execute(sql, (device_id,))
            connection.close()

            return {
                'success': True,
                'message': '设备删除成功'
            }
        except Exception as e:
            logger.error(f"删除设备失败: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'删除设备失败: {str(e)}'
            }


# 全局设备仓库实例
device_repository = DeviceRepository()