# coding=utf-8
"""
设备数据访问层模块
处理设备相关的数据库操作
"""

import logging
from typing import List, Dict, Any, Optional
import pymysql

from ..models.database import get_local_db_connection, get_external_db_connection

logger = logging.getLogger(__name__)


class DeviceRepository:
    """设备数据访问类"""

    @staticmethod
    def get_all_devices() -> Dict[str, Any]:
        """
        获取所有设备 - 优先从外部数据库获取实时设备信息
        
        Returns:
            Dict[str, Any]: 设备列表数据
        """
        external_connection = get_external_db_connection()
        if external_connection is not None:
            try:
                with external_connection.cursor(pymysql.cursors.DictCursor) as cursor:
                    cursor.execute("SELECT * FROM airport_info")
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
        
        return {
            'success': False,
            'message': '无法从外部数据库获取设备列表'
        }

    @staticmethod
    def create_device(device_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        新增设备
        
        Args:
            device_data (Dict[str, Any]): 设备数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        external_connection = get_external_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
        if connection is None:
            logger.warning("数据库连接失败，无法添加设备")
            return {
                'success': False,
                'message': '数据库连接失败，无法添加设备'
            }

        try:
            with connection.cursor() as cursor:
                sql = """
                INSERT INTO airport_info (
                    airport_id, pc_mac, model, drone_id, `desc`, project_id, `map`,
                    yukong_user, yukong_password, yukong_clientid, yukong_url, yukong_port,
                    minio_user, minio_password, minio_url, minio_port
                ) VALUES (
                    %(airport_id)s, %(pc_mac)s, %(model)s, %(drone_id)s, %(desc)s, %(project_id)s, %(map)s,
                    %(yukong_user)s, %(yukong_password)s, %(yukong_clientid)s, %(yukong_url)s, %(yukong_port)s,
                    %(minio_user)s, %(minio_password)s, %(minio_url)s, %(minio_port)s
                )
                """
                cursor.execute(sql, device_data)
            connection.close()

            return {
                'success': True,
                'message': '设备添加成功'
            }
        except Exception as e:
            logger.error(f"添加设备失败: {e}")
            if connection:
                connection.close()
            return {
                'success': False,
                'message': f'添加设备失败: {str(e)}'
            }

    @staticmethod
    def get_device_by_id(airport_id: str) -> Dict[str, Any]:
        """
        获取单个设备 - 优先从外部数据库获取实时设备信息
        
        Args:
            airport_id (str): 机场ID
            
        Returns:
            Dict[str, Any]: 设备详情
        """
        logger.info(f"开始查询设备信息，设备ID: {airport_id}")
        
        external_connection = get_external_db_connection()
        if external_connection is not None:
            try:
                logger.info(f"尝试从外部数据库查询设备: {airport_id}")
                with external_connection.cursor(pymysql.cursors.DictCursor) as cursor:
                    logger.info(f"从外部数据库查询设备: {airport_id}")
                    sql = "SELECT * FROM airport_info WHERE airport_id = %s"
                    cursor.execute(sql, (airport_id,))
                    device = cursor.fetchone()
                    logger.info(f"设备信息: {device}")
                    logger.info(f"外部数据库查询结果: {'找到设备' if device else '未找到设备'}")
                external_connection.close()

                if device:
                    logger.info(f"成功从外部数据库获取设备信息: {airport_id}")
                    return {
                        'success': True,
                        'data': device,
                        'source': 'external'
                    }
            except Exception as e:
                logger.error(f"从外部数据库查询设备失败: {e}")
                external_connection.close()
        
        # 如果外部数据库没有找到设备，则尝试本地数据库
        local_connection = get_local_db_connection()
        if local_connection is not None:
            try:
                with local_connection.cursor(pymysql.cursors.DictCursor) as cursor:
                    sql = "SELECT * FROM airport_info WHERE airport_id = %s"
                    cursor.execute(sql, (airport_id,))
                    device = cursor.fetchone()
                local_connection.close()
                
                if device:
                    logger.info(f"成功从本地数据库获取设备信息: {airport_id}")
                    return {
                        'success': True,
                        'data': device,
                        'source': 'local'
                    }
            except Exception as e:
                logger.error(f"从本地数据库查询设备失败: {e}")
                local_connection.close()
        
        # 如果都没有找到设备
        logger.warning(f"设备未找到，设备ID: {airport_id}")
        return {
            'success': False,
            'message': f'设备未找到: {airport_id}'
        }

    @staticmethod
    def update_device(airport_id: str, device_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新设备
        
        Args:
            airport_id (str): 机场ID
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
                update_fields = {k: v for k, v in device_data.items() if k != 'airport_id'}
                if not update_fields:
                    connection.close()
                    return {
                        'success': False,
                        'message': '没有需要更新的字段'
                    }

                valid_fields = {k: v for k, v in update_fields.items() if k in [
                    'pc_mac', 'model', 'drone_id', 'desc', 'project_id', 'map',
                    'yukong_user', 'yukong_password', 'yukong_clientid', 'yukong_url',
                    'yukong_port', 'minio_user', 'minio_password', 'minio_url', 'minio_port'
                ]}

                set_clause = ", ".join(
                    [f"`{key}` = %({key})s" if key in ['desc', 'map'] else f"{key} = %({key})s" for key in
                     valid_fields.keys()])
                sql = f"UPDATE airport_info SET {set_clause} WHERE airport_id = %(airport_id)s"
                update_fields = valid_fields
                update_fields['airport_id'] = airport_id

                cursor.execute(sql, update_fields)
            connection.close()

            return {
                'success': True,
                'message': '设备更新成功'
            }
        except Exception as e:
            logger.error(f"更新设备失败: {e}")
            if connection:
                connection.close()
            return {
                'success': False,
                'message': f'更新设备失败: {str(e)}'
            }

    @staticmethod
    def delete_device(airport_id: str) -> Dict[str, Any]:
        """
        删除设备
        
        Args:
            airport_id (str): 机场ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        external_connection = get_external_db_connection()
        connection = external_connection
        
        if connection is None:
            logger.warning("数据库连接失败，无法删除设备")
            return {
                'success': False,
                'message': '数据库连接失败，无法删除设备'
            }

        try:
            with connection.cursor() as cursor:
                sql = "DELETE FROM airport_info WHERE airport_id = %s"
                cursor.execute(sql, (airport_id,))
            connection.close()

            return {
                'success': True,
                'message': '设备删除成功'
            }
        except Exception as e:
            logger.error(f"删除设备失败: {e}")
            if connection:
                connection.close()
            return {
                'success': False,
                'message': f'删除设备失败: {str(e)}'
            }

    @staticmethod
    def delete_devices_batch(airport_ids: List[str]) -> Dict[str, Any]:
        """
        批量删除设备
        
        Args:
            airport_ids (List[str]): 机场ID列表
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        external_connection = get_external_db_connection()
        connection = external_connection
        
        if connection is None:
            logger.warning("数据库连接失败，无法批量删除设备")
            return {
                'success': False,
                'message': '数据库连接失败，无法批量删除设备'
            }

        try:
            if not airport_ids:
                return {
                    'success': False,
                    'message': '未提供要删除的设备ID'
                }

            placeholders = ','.join(['%s'] * len(airport_ids))
            sql = f"DELETE FROM airport_info WHERE airport_id IN ({placeholders})"

            with connection.cursor() as cursor:
                cursor.execute(sql, airport_ids)
            connection.close()

            return {
                'success': True,
                'message': f'成功删除 {len(airport_ids)} 个设备'
            }
        except Exception as e:
            logger.error(f"批量删除设备失败: {e}")
            if connection:
                connection.close()
            return {
                'success': False,
                'message': f'批量删除设备失败: {str(e)}'
            }

    @staticmethod
    def get_online_devices() -> Dict[str, Any]:
        """
        获取所有在线设备 - 优先从外部数据库获取实时在线设备信息
        
        Returns:
            Dict[str, Any]: 在线设备列表数据
        """
        # 尝试连接外部数据库获取实时在线设备信息
        logger.info("开始获取在线设备列表请求(外部数据库)")
        external_connection = get_external_db_connection()
        if external_connection is not None:
            try:
                logger.info("外部数据库连接成功，开始查询在线设备信息")
                with external_connection.cursor(pymysql.cursors.DictCursor) as cursor:
                    cursor.execute("SELECT * FROM airport_state")
                    online_devices = cursor.fetchall()
                    logger.info(f"从外部数据库获取到 {len(online_devices)} 条在线设备记录")
                external_connection.close()
                return {
                    'success': True,
                    'data': online_devices,
                    'source': 'external'
                }
            except Exception as e:
                logger.error(f"从外部数据库查询在线设备信息失败: {e}")
                external_connection.close()
        
        return {
            'success': False,
            'message': '无法从外部数据库获取在线设备信息'
        }

    @staticmethod
    def get_device_list() -> Dict[str, Any]:
        """
        获取所有设备列表 - 从本地数据库获取
        
        Returns:
            Dict[str, Any]: 设备列表数据
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败")
            return {
                'success': False,
                'message': '数据库连接失败'
            }

        try:
            with connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute("""
                    SELECT 
                        d.id,
                        d.airport_id,
                        d.pc_mac,
                        d.drone_id,
                        d.project_id,
                        d.project_name,
                        d.desc,
                        d.server_ip,
                        d.server_port
                    FROM device_info d
                    ORDER BY d.id DESC
                """)
                devices = cursor.fetchall()
            connection.close()
            return {
                'success': True,
                'data': devices
            }
        except Exception as e:
            logger.error(f"获取设备列表失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取设备列表失败: {str(e)}'
            }

    @staticmethod
    def get_device_info_by_id(device_id: int) -> Dict[str, Any]:
        """
        根据ID获取单个设备信息 - 从本地数据库获取
        
        Args:
            device_id (int): 设备ID
            
        Returns:
            Dict[str, Any]: 设备详情
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败")
            return {
                'success': False,
                'message': '数据库连接失败'
            }

        try:
            with connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute("""
                    SELECT 
                        d.id,
                        d.airport_id,
                        d.pc_mac,
                        d.drone_id,
                        d.project_id,
                        d.project_name,
                        d.desc,
                        d.server_ip,
                        d.server_port
                    FROM device_info d
                    WHERE d.id = %s
                """, (device_id,))
                device = cursor.fetchone()
                
            connection.close()
            
            if device:
                return {
                    'success': True,
                    'data': device
                }
            else:
                return {
                    'success': False,
                    'message': '未找到指定设备'
                }
        except Exception as e:
            logger.error(f"获取设备详情失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取设备详情失败: {str(e)}'
            }

    @staticmethod
    def create_device_info(device_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        新增设备信息到本地数据库
        
        Args:
            device_data (Dict[str, Any]): 设备数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败，无法添加设备信息")
            return {
                'success': False,
                'message': '数据库连接失败，无法添加设备信息'
            }

        # 处理 project_id 为 None 的情况
        if device_data.get('project_id') is None:
            device_data['project_id'] = '0'

        try:
            with connection.cursor() as cursor:
                sql = """
                INSERT INTO device_info (
                    airport_id, pc_mac, drone_id, project_id, project_name, `desc`, server_ip, server_port
                ) VALUES (
                    %(airport_id)s, %(pc_mac)s, %(drone_id)s, %(project_id)s, %(project_name)s, %(desc)s, %(server_ip)s, %(server_port)s
                )
                """
                cursor.execute(sql, device_data)
            connection.close()

            return {
                'success': True,
                'message': '设备添加成功'
            }
        except Exception as e:
            logger.error(f"添加设备失败: {e}")
            if connection:
                connection.close()
            return {
                'success': False,
                'message': f'添加设备失败: {str(e)}'
            }

    @staticmethod
    def get_device_info_by_id(device_id: int) -> Dict[str, Any]:
        """
        根据ID获取单个设备信息 - 从本地数据库获取
        
        Args:
            device_id (int): 设备ID
            
        Returns:
            Dict[str, Any]: 设备详情
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败")
            return {
                'success': False,
                'message': '数据库连接失败'
            }

        try:
            with connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute("""
                    SELECT 
                        d.id,
                        d.airport_id,
                        d.pc_mac,
                        d.drone_id,
                        d.project_id,
                        d.project_name,
                        d.desc,
                        d.server_ip,
                        d.server_port
                    FROM device_info d
                    WHERE d.id = %s
                """, (device_id,))
                device = cursor.fetchone()
                
            connection.close()
            
            if device:
                return {
                    'success': True,
                    'data': device
                }
            else:
                return {
                    'success': False,
                    'message': '未找到指定设备'
                }
        except Exception as e:
            logger.error(f"获取设备详情失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取设备详情失败: {str(e)}'
            }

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
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败，无法更新设备信息")
            return {
                'success': False,
                'message': '数据库连接失败，无法更新设备信息'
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

                # 处理 project_id 为 None 的情况
                if 'project_id' in update_fields and update_fields['project_id'] is None:
                    update_fields['project_id'] = '0'

                set_clause = ", ".join([f"`{key}` = %({key})s" if key in ['desc', 'project_name'] else f"{key} = %({key})s" for key in update_fields.keys()])
                sql = f"UPDATE device_info SET {set_clause} WHERE id = %(id)s"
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
                connection.close()
            return {
                'success': False,
                'message': f'更新设备失败: {str(e)}'
            }

    @staticmethod
    def delete_device_info(device_id: int) -> Dict[str, Any]:
        """
        删除设备信息
        
        Args:
            device_id (int): 设备ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败，无法删除设备信息")
            return {
                'success': False,
                'message': '数据库连接失败，无法删除设备信息'
            }

        try:
            with connection.cursor() as cursor:
                sql = "DELETE FROM device_info WHERE id = %s"
                cursor.execute(sql, (device_id,))
            connection.close()

            return {
                'success': True,
                'message': '设备删除成功'
            }
        except Exception as e:
            logger.error(f"删除设备失败: {e}")
            if connection:
                connection.close()
            return {
                'success': False,
                'message': f'删除设备失败: {str(e)}'
            }

    @staticmethod
    def delete_device_list_batch(device_ids: List[int]) -> Dict[str, Any]:
        """
        批量删除设备信息
        
        Args:
            device_ids (List[int]): 设备ID列表
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败，无法批量删除设备信息")
            return {
                'success': False,
                'message': '数据库连接失败，无法批量删除设备信息'
            }

        try:
            if not device_ids:
                return {
                    'success': False,
                    'message': '未提供要删除的设备ID'
                }

            placeholders = ','.join(['%s'] * len(device_ids))
            sql = f"DELETE FROM device_info WHERE id IN ({placeholders})"

            with connection.cursor() as cursor:
                cursor.execute(sql, device_ids)
            connection.close()

            return {
                'success': True,
                'message': f'成功删除 {len(device_ids)} 个设备'
            }
        except Exception as e:
            logger.error(f"批量删除设备失败: {e}")
            if connection:
                connection.close()
            return {
                'success': False,
                'message': f'批量删除设备失败: {str(e)}'
            }

    def get_external_db_config_from_devices(self) -> Dict[str, Any]:
        """
        从本地device_info表获取外部数据库配置
        
        Returns:
            Dict[str, Any]: 外部数据库配置
        """
        # 获取设备列表
        result = self.get_device_list()
        
        # 如果成功获取到设备列表，尝试从中获取外部数据库配置
        if result.get('success') and result.get('data'):
            devices = result['data']
            # 使用第一个设备的server_ip和server_port作为外部数据库配置
            # 在实际应用中，您可能需要根据特定条件选择设备
            if devices and len(devices) > 0:
                device = devices[0]
                return {
                    'host': device.get('server_ip'),
                    'port': device.get('server_port'),
                    'user': 'boeye',  # 使用默认用户名
                    'password': 'bolight3',  # 使用默认密码
                    'database': 'CPCS_ALG_INFO',  # 使用默认数据库名
                    'charset': 'utf8mb4',
                    'autocommit': True,
                    'connect_timeout': 5,
                    'read_timeout': 5,
                    'write_timeout': 5
                }
        
        # 如果从设备信息获取失败，返回None表示使用默认配置
        return None


# 全局设备仓库实例
device_repository = DeviceRepository()