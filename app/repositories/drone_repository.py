# coding=utf-8
"""
无人机数据访问层模块
处理无人机相关的数据库操作
"""

import logging
from typing import List, Dict, Any, Optional
import pymysql

from ..models.database import get_local_db_connection, get_external_db_connection

logger = logging.getLogger(__name__)


class DroneRepository:
    """无人机数据访问类"""

    @staticmethod
    def get_all_drones() -> Dict[str, Any]:
        """
        获取所有无人机信息 - 优先从外部数据库获取实时设备信息
        
        Returns:
            Dict[str, Any]: 无人机列表数据
        """
        # 尝试连接外部数据库获取实时设备信息
        external_connection = get_external_db_connection()
        if external_connection is not None:
            try:
                with external_connection.cursor(pymysql.cursors.DictCursor) as cursor:
                    cursor.execute("SELECT * FROM drone_info")
                    devices = cursor.fetchall()
                    logger.info(f"从外部数据库获取到 {len(devices)} 条无人机信息记录")
                external_connection.close()
                return {
                    'success': True,
                    'data': devices,
                    'source': 'external'
                }
            except Exception as e:
                logger.error(f"从外部数据库获取无人机信息列表失败: {e}")
                external_connection.close()

        # 如果外部数据库连接失败或查询失败，回退到本地数据库
        connection = get_local_db_connection()
        if connection is None:
            return {
                'success': False,
                'error': '数据库连接失败',
                'data': []
            }

        try:
            with connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute("SELECT * FROM drone_info")
                devices = cursor.fetchall()
            connection.close()
            return {
                'success': True,
                'data': devices,
                'source': 'local'
            }
        except Exception as e:
            logger.error(f"获取无人机信息列表失败: {e}")
            connection.close()
            return {
                'success': False,
                'error': str(e),
                'data': []
            }

    @staticmethod
    def create_drone(drone_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        新增无人机信息
        
        Args:
            drone_data (Dict[str, Any]): 无人机数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        connection = get_external_db_connection()
        if connection is None:
            return {
                'success': False,
                'error': '数据库连接失败'
            }

        try:
            with connection.cursor() as cursor:
                sql = """
                    INSERT INTO drone_info (
                        drone_id, camera_id, model, image_type, radius, task_height_offset, `desc`
                    ) VALUES (
                        %(drone_id)s, %(camera_id)s, %(model)s, %(image_type)s, %(radius)s, %(task_height_offset)s, %(desc)s
                    )
                    """
                # 设置默认值
                if 'camera_id' not in drone_data:
                    drone_data['camera_id'] = ''
                if 'model' not in drone_data:
                    drone_data['model'] = ''
                if 'image_type' not in drone_data:
                    drone_data['image_type'] = ''
                if 'radius' not in drone_data or drone_data['radius'] == '':
                    drone_data['radius'] = 0
                if 'task_height_offset' not in drone_data or drone_data['task_height_offset'] == '':
                    drone_data['task_height_offset'] = 0
                if 'desc' not in drone_data:
                    drone_data['desc'] = ''

                cursor.execute(sql, drone_data)
            connection.close()

            return {
                'success': True,
                'message': '无人机信息添加成功'
            }
        except Exception as e:
            logger.error(f"添加无人机信息失败: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    @staticmethod
    def get_drone_by_id(drone_id: str) -> Dict[str, Any]:
        """
        获取单个无人机信息 - 优先从外部数据库获取实时设备信息
        
        Args:
            drone_id (str): 无人机ID
            
        Returns:
            Dict[str, Any]: 无人机详情
        """
        # 尝试连接外部数据库获取实时设备信息
        external_connection = get_external_db_connection()
        if external_connection is not None:
            try:
                with external_connection.cursor(pymysql.cursors.DictCursor) as cursor:
                    sql = "SELECT * FROM drone_info WHERE drone_id = %s"
                    cursor.execute(sql, (drone_id,))
                    device = cursor.fetchone()
                external_connection.close()

                if device:
                    return {
                        'success': True,
                        'data': device,
                        'source': 'external'
                    }
            except Exception as e:
                logger.error(f"从外部数据库查询无人机信息失败: {e}")
                external_connection.close()

        # 如果外部数据库连接失败或查询失败，回退到本地数据库
        connection = get_local_db_connection()
        if connection is None:
            return {
                'success': False,
                'error': '数据库连接失败'
            }

        try:
            with connection.cursor(pymysql.cursors.DictCursor) as cursor:
                sql = "SELECT * FROM drone_info WHERE drone_id = %s"
                cursor.execute(sql, (drone_id,))
                device = cursor.fetchone()
            connection.close()

            if device:
                return {
                    'success': True,
                    'data': device,
                    'source': 'local'
                }
            else:
                return {
                    'success': False,
                    'error': '无人机信息不存在'
                }
        except Exception as e:
            logger.error(f"查询无人机信息失败: {e}")
            connection.close()
            return {
                'success': False,
                'error': str(e)
            }

    @staticmethod
    def update_drone(drone_id: str, drone_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新无人机信息
        
        Args:
            drone_id (str): 无人机ID
            drone_data (Dict[str, Any]): 无人机数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        connection = get_external_db_connection()
        if connection is None:
            return {
                'success': False,
                'error': '数据库连接失败'
            }

        try:
            with connection.cursor() as cursor:
                # 构建动态更新SQL
                update_fields = {k: v for k, v in drone_data.items() if k != 'drone_id'}
                # 设置默认值
                if 'camera_id' not in update_fields:
                    update_fields['camera_id'] = ''
                if 'model' not in update_fields:
                    update_fields['model'] = ''
                if 'image_type' not in update_fields:
                    update_fields['image_type'] = ''
                if 'radius' not in update_fields or update_fields['radius'] == '':
                    update_fields['radius'] = 0
                if 'task_height_offset' not in update_fields or update_fields['task_height_offset'] == '':
                    update_fields['task_height_offset'] = 0.0
                if 'desc' not in update_fields:
                    update_fields['desc'] = ''

                if not update_fields:
                    connection.close()
                    return {
                        'success': False,
                        'error': '没有需要更新的字段'
                    }

                set_clause = ", ".join(
                    [f"`{key}` = %({key})s" if key == 'desc' else f"{key} = %({key})s" for key in update_fields.keys()])
                sql = f"UPDATE drone_info SET {set_clause} WHERE drone_id = %(drone_id)s"
                update_fields['drone_id'] = drone_id

                cursor.execute(sql, update_fields)
                affected_rows = cursor.rowcount
            connection.close()

            # 即使没有实际更新（affected_rows为0），也应该返回成功
            # 因为这表示资源存在且请求是合法的
            return {
                'success': True,
                'message': '无人机信息更新成功'
            }
        except Exception as e:
            logger.error(f"更新无人机信息失败: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    @staticmethod
    def delete_drone(drone_id: str) -> Dict[str, Any]:
        """
        删除无人机信息
        
        Args:
            drone_id (str): 无人机ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        connection = get_external_db_connection()
        if connection is None:
            return {
                'success': False,
                'error': '数据库连接失败'
            }

        try:
            with connection.cursor() as cursor:
                sql = "DELETE FROM drone_info WHERE drone_id = %s"
                cursor.execute(sql, (drone_id,))
                affected_rows = cursor.rowcount
            connection.close()

            if affected_rows > 0:
                return {
                    'success': True,
                    'message': '无人机信息删除成功'
                }
            else:
                return {
                    'success': False,
                    'error': '无人机信息不存在或删除失败'
                }
        except Exception as e:
            logger.error(f"删除无人机信息失败: {e}")
            return {
                'success': False,
                'error': str(e)
            }


# 全局无人机仓库实例
drone_repository = DroneRepository()