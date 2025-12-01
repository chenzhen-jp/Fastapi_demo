# coding=utf-8
"""
任务数据访问层模块
处理任务相关的数据库操作
"""

import json
import logging
import random
from typing import List, Dict, Any, Optional
from datetime import datetime

from ..models.database import get_local_db_connection, get_external_db_connection

logger = logging.getLogger(__name__)


class TaskRepository:
    """任务数据访问类"""

    @staticmethod
    def get_all_tasks() -> Dict[str, Any]:
        """
        获取所有任务
        
        Returns:
            Dict[str, Any]: 任务列表数据
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败")
            return {
                'success': False,
                'message': '数据库连接失败'
            }

        try:
            with connection.cursor() as cursor:
                sql = """
                SELECT 
                    id, plan_id, task_id, task_name, plan_type, area_name, execution_device, pc_mac, project_id, project_name,
                    start_time, end_time, polygon_coordinates,
                    task_types, remarks, status, created_at, updated_at, statistic_period
                FROM construction_tasks
                ORDER BY start_time DESC
                """
                cursor.execute(sql)
                tasks = cursor.fetchall()

                tasks_list = []
                for task in tasks:
                    if isinstance(task, dict):
                        task_dict = task
                    else:
                        columns = [desc[0] for desc in cursor.description]
                        task_dict = dict(zip(columns, task))

                    status_mapping = {
                        '未开始': '待执行',
                        '进行中': '进行中',
                        '已结束': '已完成',
                        '已取消': '已取消'
                    }
                    task_dict['status'] = status_mapping.get(task_dict.get('status', '未开始'), '待执行')

                    if task_dict['start_time']:
                        task_dict['start_time'] = task_dict['start_time'].strftime('%Y-%m-%d %H:%M')
                    if task_dict['end_time']:
                        task_dict['end_time'] = task_dict['end_time'].strftime('%Y-%m-%d %H:%M')

                    if task_dict['task_types']:
                        try:
                            if isinstance(task_dict['task_types'], str):
                                task_dict['task_types'] = json.loads(task_dict['task_types'])
                        except (json.JSONDecodeError, TypeError):
                            pass

                    tasks_list.append(task_dict)
                
                logger.info("任务列表数据: %s", tasks_list)
            connection.close()

            return {
                'success': True,
                'data': tasks_list
            }
        except Exception as e:
            logger.error(f"获取任务列表失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取任务列表失败: {str(e)}'
            }

    @staticmethod
    def create_task(task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建新任务
        
        Args:
            task_data (Dict[str, Any]): 任务数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败，无法保存任务")
            return {
                'success': False,
                'message': '数据库连接失败，无法保存任务'
            }

        try:
            logger.info("接收到的任务数据: %s", task_data)

            required_fields = ['task_name', 'plan_type', 'area_name', 'execution_device', 'start_time', 'end_time']
            for field in required_fields:
                if not task_data.get(field):
                    return {
                        'success': False,
                        'message': f'缺少必填字段: {field}'
                    }

            status_mapping = {
                '待执行': '未开始',
                '进行中': '进行中',
                '已完成': '已结束',
                '已取消': '已取消'
            }
            db_status = status_mapping.get(task_data.get('status', '待执行'), '未开始')

            polygon_coordinates = task_data.get('polygon_coordinates', [])
            if isinstance(polygon_coordinates, str):
                try:
                    polygon_coordinates = json.loads(polygon_coordinates)
                except (json.JSONDecodeError, TypeError):
                    polygon_coordinates = []

            task_types = task_data.get('task_types', [])
            if isinstance(task_types, str):
                try:
                    task_types = json.loads(task_types)
                except (json.JSONDecodeError, TypeError):
                    task_types = []
            random_digits = ''.join([str(random.randint(0, 9)) for _ in range(19)])
            task_id_value = f"000000-{random_digits}"
            insert_data = {
                'plan_id': task_data.get('plan_id', 0),
                'task_name': task_data['task_name'],
                'task_id': task_id_value,
                'plan_type': task_data['plan_type'],
                'area_name': task_data['area_name'],
                'execution_device': task_data['execution_device'],
                'pc_mac': task_data.get('pc_mac', ''),
                'project_id': task_data.get('project_id', '0'),
                'project_name': task_data.get('project_name', ''),
                'start_time': task_data['start_time'],
                'end_time': task_data['end_time'],
                'polygon_coordinates': json.dumps(polygon_coordinates) if polygon_coordinates else None,
                'task_types': json.dumps(task_types) if task_types else None,
                'remarks': task_data.get('remarks', ''),
                'status': db_status,
                'statistic_period': task_data.get('statistic_period', '')
            }

            with connection.cursor() as cursor:
                sql = """
                INSERT INTO construction_tasks 
                (plan_id, task_name, task_id, plan_type, area_name, execution_device, pc_mac, project_id, project_name,
                 start_time, end_time, polygon_coordinates, task_types, remarks, status, statistic_period)
                VALUES 
                (%(plan_id)s, %(task_name)s, %(task_id)s, %(plan_type)s, %(area_name)s, %(execution_device)s, %(pc_mac)s, %(project_id)s, %(project_name)s,
                 %(start_time)s, %(end_time)s, %(polygon_coordinates)s, %(task_types)s, %(remarks)s, %(status)s, %(statistic_period)s)
                """
                cursor.execute(sql, insert_data)
                task_id = cursor.lastrowid

            connection.commit()
            connection.close()

            return {
                'success': True,
                'data': {
                    'task_id': task_id
                }
            }
        except Exception as e:
            logger.error(f"保存任务出错: {e}")
            connection.rollback()
            connection.close()
            return {
                'success': False,
                'message': f'保存任务失败: {str(e)}'
            }

    @staticmethod
    def get_task_by_id(task_id: int) -> Dict[str, Any]:
        """
        根据ID获取任务详情
        
        Args:
            task_id (int): 任务ID
            
        Returns:
            Dict[str, Any]: 任务详情
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败")
            return {
                'success': False,
                'message': '数据库连接失败'
            }

        try:
            with connection.cursor() as cursor:
                sql = """
                SELECT 
                    id, plan_id, task_name, task_id, plan_type, area_name, execution_device, pc_mac, project_id, project_name,
                    start_time, end_time, polygon_coordinates,statistic_period,
                    task_types, remarks, status, created_at, updated_at
                FROM construction_tasks WHERE id = %s
                """
                cursor.execute(sql, (task_id,))
                task = cursor.fetchone()

                if not task:
                    connection.close()
                    return {
                        'success': False,
                        'message': '未找到指定任务'
                    }

                if isinstance(task, dict):
                    task_dict = task
                else:
                    columns = [desc[0] for desc in cursor.description]
                    task_dict = dict(zip(columns, task))

                status_mapping = {
                    '未开始': '待执行',
                    '进行中': '进行中',
                    '已结束': '已完成',
                    '已取消': '已取消'
                }
                task_dict['status'] = status_mapping.get(task_dict.get('status', '未开始'), '待执行')

                if task_dict['start_time']:
                    task_dict['start_time'] = task_dict['start_time'].strftime('%Y-%m-%d %H:%M')
                if task_dict['end_time']:
                    task_dict['end_time'] = task_dict['end_time'].strftime('%Y-%m-%d %H:%M')

                if task_dict['task_types']:
                    try:
                        if isinstance(task_dict['task_types'], str):
                            task_dict['task_types'] = json.loads(task_dict['task_types'])
                    except (json.JSONDecodeError, TypeError):
                        pass

            connection.close()

            return {
                'success': True,
                'data': task_dict
            }
        except Exception as e:
            logger.error(f"获取任务详情失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取任务详情失败: {str(e)}'
            }

    @staticmethod
    def update_task(task_id: int, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新任务
        
        Args:
            task_id (int): 任务ID
            task_data (Dict[str, Any]): 任务数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败，无法更新任务")
            return {
                'success': False,
                'message': '数据库连接失败，无法更新任务'
            }

        try:
            logger.info("接收到的任务更新数据: %s", task_data)

            status_mapping = {
                '待执行': '未开始',
                '进行中': '进行中',
                '已完成': '已结束',
                '已取消': '已取消'
            }
            db_status = status_mapping.get(task_data.get('status', '待执行'), '未开始')

            polygon_coordinates = task_data.get('polygon_coordinates', [])
            if isinstance(polygon_coordinates, str):
                try:
                    polygon_coordinates = json.loads(polygon_coordinates)
                except (json.JSONDecodeError, TypeError):
                    polygon_coordinates = []

            task_types = task_data.get('task_types', [])
            if isinstance(task_types, str):
                try:
                    task_types = json.loads(task_types)
                except (json.JSONDecodeError, TypeError):
                    task_types = []

            update_data = {
                'plan_id': task_data.get('plan_id', 0),
                'task_name': task_data.get('task_name'),
                'plan_type': task_data.get('plan_type'),
                'area_name': task_data.get('area_name'),
                'execution_device': task_data.get('execution_device'),
                'pc_mac': task_data.get('pc_mac', ''),
                'project_id': task_data.get('project_id', '0'),
                'project_name': task_data.get('project_name', ''),
                'start_time': task_data.get('start_time'),
                'end_time': task_data.get('end_time'),
                'polygon_coordinates': json.dumps(polygon_coordinates) if polygon_coordinates else None,
                'task_types': json.dumps(task_types) if task_types else None,
                'remarks': task_data.get('remarks', ''),
                'status': db_status,
                'task_id': task_id,
                'statistic_period': task_data.get('statistic_period', '')
            }

            with connection.cursor() as cursor:
                sql = """
                UPDATE construction_tasks SET
                    plan_id = %(plan_id)s,
                    task_name = %(task_name)s,
                    plan_type = %(plan_type)s,
                    area_name = %(area_name)s,
                    execution_device = %(execution_device)s,
                    pc_mac = %(pc_mac)s,
                    project_id = %(project_id)s,
                    project_name = %(project_name)s,
                    start_time = %(start_time)s,
                    end_time = %(end_time)s,
                    polygon_coordinates = %(polygon_coordinates)s,
                    task_types = %(task_types)s,
                    remarks = %(remarks)s,
                    status = %(status)s,
                    statistic_period = %(statistic_period)s
                WHERE id = %(task_id)s
                """
                cursor.execute(sql, update_data)

            connection.commit()
            connection.close()

            return {
                'success': True,
                'message': '任务更新成功'
            }
        except Exception as e:
            logger.error(f"更新任务出错: {e}")
            connection.rollback()
            connection.close()
            return {
                'success': False,
                'message': f'更新任务失败: {str(e)}'
            }

    @staticmethod
    def delete_task(task_id: int) -> Dict[str, Any]:
        """
        删除任务
        
        Args:
            task_id (int): 任务ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败，无法删除任务")
            return {
                'success': False,
                'message': '数据库连接失败，无法删除任务'
            }

        try:
            with connection.cursor() as cursor:
                sql = "DELETE FROM construction_tasks WHERE id = %s"
                cursor.execute(sql, (task_id,))

            connection.commit()
            connection.close()

            return {
                'success': True,
                'message': '任务删除成功'
            }
        except Exception as e:
            logger.error(f"删除任务出错: {e}")
            connection.rollback()
            connection.close()
            return {
                'success': False,
                'message': f'删除任务失败: {str(e)}'
            }

    @staticmethod
    def start_task(task_id: int) -> Dict[str, Any]:
        """
        启动任务
        
        Args:
            task_id (int): 任务ID
            
        Returns:
            Dict[str, Any]: 启动结果
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败，无法启动任务")
            return {
                'success': False,
                'message': '数据库连接失败，无法启动任务'
            }

        try:
            with connection.cursor() as cursor:
                sql = "UPDATE construction_tasks SET status = '进行中' WHERE id = %s"
                cursor.execute(sql, (task_id,))

            connection.commit()
            connection.close()

            return {
                'success': True,
                'message': '任务启动成功'
            }
        except Exception as e:
            logger.error(f"启动任务出错: {e}")
            connection.rollback()
            connection.close()
            return {
                'success': False,
                'message': f'启动任务失败: {str(e)}'
            }
    @staticmethod
    def get_all_tasks_list() -> Dict[str, Any]:
        """
        获取外部数据库所有任务列表

        Returns:
            Dict[str, Any]: 任务列表
        """
        connection = get_external_db_connection()
        if connection is None:
            logger.warning("数据库连接失败")
            return {
                'success': False,
                'message': '数据库连接失败'
            }

        try:
            with connection.cursor() as cursor:
                sql = """
                        SELECT 
                            task_id, task_desc, task_assigner_status, task_assigner_start_time, 
                            task_assigner_end_time, report_status, report_start_time, report_end_time,
                             project_id, map, result, area, task_height, task_type, task_str, 
                             create_time, plan_time, start_time, end_time, utm_zone, ori_message, pc_mac, 
                             task_ready, error_info
                        FROM task_info
                        ORDER BY start_time DESC
                        """
                cursor.execute(sql)
                tasks = cursor.fetchall()

                tasks_list = []
                for task in tasks:
                    if isinstance(task, dict):
                        task_dict = task
                    else:
                        columns = [desc[0] for desc in cursor.description]
                        task_dict = dict(zip(columns, task))

                    status_mapping = {
                        '-1': '待执行',
                        '1': '进行中',
                        '2': '已完成',
                        '3': '失败',
                        '97': '取消'
                    }
                    # 使用 result 字段作为状态来源
                    task_dict['status'] = status_mapping.get(str(task_dict.get('result', '-1')), '未知')

                    if task_dict['start_time']:
                        task_dict['start_time'] = task_dict['start_time'].strftime('%Y-%m-%d %H:%M')
                    if task_dict['end_time']:
                        task_dict['end_time'] = task_dict['end_time'].strftime('%Y-%m-%d %H:%M')

                    # 处理任务类型字段
                    if task_dict.get('task_type'):
                        try:
                            if isinstance(task_dict['task_type'], str):
                                task_dict['task_types'] = json.loads(task_dict['task_type'])
                            else:
                                task_dict['task_types'] = task_dict['task_type']
                        except (json.JSONDecodeError, TypeError):
                            task_dict['task_types'] = [task_dict['task_type']] if task_dict['task_type'] else []
                    else:
                        task_dict['task_types'] = []

                    tasks_list.append(task_dict)

                logger.info("任务列表数据: %s", tasks_list)
            connection.close()

            return {
                'success': True,
                'data': tasks_list
            }
        except Exception as e:
            logger.error(f"获取任务列表失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取任务列表失败: {str(e)}'
            }
    def get_tasks_list_by_id(self, task_id: int) -> Dict[str, Any]:
        """
        根据ID获取任务详情

        Args:
            task_id (int): 任务ID

        Returns:
            Dict[str, Any]: 任务详情
        """
        return self._get_tasks_list_by_id(task_id)

    def get_tasks_list_by_string_id(self, task_id: str) -> Dict[str, Any]:
        """
        根据字符串ID获取任务详情

        Args:
            task_id (str): 任务ID

        Returns:
            Dict[str, Any]: 任务详情
        """
        connection = get_external_db_connection()
        if connection is None:
            logger.warning("数据库连接失败")
            return {
                'success': False,
                'message': '数据库连接失败'
            }

        try:
            with connection.cursor() as cursor:
                # 使用task_id字段而不是id字段进行查询
                sql = """
                        SELECT 
                            task_id, task_desc, task_assigner_status, task_assigner_start_time, 
                            task_assigner_end_time, report_status, report_start_time, report_end_time,
                             project_id, map, result, area, task_height, task_type, task_str, 
                             create_time, plan_time, start_time, end_time, utm_zone, ori_message, pc_mac, 
                             task_ready, error_info
                        FROM task_info WHERE task_id = %s
                        """
                sql_alg_info = """
                        SELECT 
                            alg_task_id, project_id, task_id, airport_id, 
                            drone_id, camera_id, area, image_num, create_time, 
                            start_time, end_time, drone_status, data_collect_status, 
                            task_spliter_status, bdm_status, map_2d_status, infer_v2_status, 
                            infer_status, analysis_status, alt_map_status, result, 
                            data_collect_start_time, data_collect_end_time, task_spliter_start_time, 
                            task_spliter_end_time, bdm_start_time, bdm_end_time, map_2d_start_time, 
                            map_2d_end_time, infer_v2_start_time, infer_v2_end_time, infer_start_time, 
                            infer_end_time, analysis_start_time, analysis_end_time, alt_map_start_time, 
                            alt_map_end_time, sub_task_number, route_data, route_data_url, drone_start_time, 
                            drone_end_time, image_path, break_point, flight_id, map, utm_zone, airport_lat, 
                            airport_lon, airport_alt, pc_mac, forced_flight
                        FROM alg_task_info WHERE task_id = %s
                        """
                
                # 查询task_info表
                cursor.execute(sql, (task_id,))
                task = cursor.fetchone()
                task_columns = [desc[0] for desc in cursor.description] if cursor.description else []
                
                # 查询alg_task_info表
                cursor.execute(sql_alg_info, (task_id,))
                task_info = cursor.fetchone()
                task_info_columns = [desc[0] for desc in cursor.description] if cursor.description else []

                # 如果两个表都没有数据，则返回未找到
                if not task and not task_info:
                    connection.close()
                    return {
                        'success': False,
                        'message': '未找到指定任务'
                    }

                # 处理task_info数据
                task_dict = {}
                if task:
                    if isinstance(task, dict):
                        task_dict = task
                    else:
                        task_dict = dict(zip(task_columns, task))
                    
                # 处理alg_task_info数据
                task_dict_info = {}
                if task_info:
                    if isinstance(task_info, dict):
                        task_dict_info = task_info
                    else:
                        task_dict_info = dict(zip(task_info_columns, task_info))

                # 状态映射
                status_mapping = {
                    '-1': '待执行',
                    '1': '进行中',
                    '2': '已完成',
                    '3': '失败'
                }
                
                # 优先使用task_info表中的result字段
                result_value = task_dict.get('result') if task_dict.get('result') is not None else task_dict_info.get('result', '-1')
                task_dict['status'] = status_mapping.get(str(result_value), '未知')

                # 时间格式化
                time_fields = ['start_time', 'end_time', 'create_time']
                for field in time_fields:
                    # 优先处理task_info表中的时间字段
                    if task_dict.get(field) and hasattr(task_dict[field], 'strftime'):
                        task_dict[field] = task_dict[field].strftime('%Y-%m-%d %H:%M')
                    # 如果task_info中没有，则处理task_info_info表中的时间字段
                    elif task_dict_info.get(field) and hasattr(task_dict_info[field], 'strftime'):
                        task_dict_info[field] = task_dict_info[field].strftime('%Y-%m-%d %H:%M')
                        
                # 处理任务类型字段
                task_type_source = task_dict if task_dict.get('task_type') is not None else task_dict_info
                if task_type_source.get('task_type'):
                    try:
                        if isinstance(task_type_source['task_type'], str):
                            task_dict['task_types'] = json.loads(task_type_source['task_type'])
                        else:
                            task_dict['task_types'] = task_type_source['task_type']
                    except (json.JSONDecodeError, TypeError):
                        task_dict['task_types'] = [task_type_source['task_type']] if task_type_source['task_type'] else []
                else:
                    task_dict['task_types'] = []

                # 合并两个表的数据，task_info优先
                merged_task_info = {**task_dict_info, **task_dict}
                
                logger.info("任务列表详情数据: %s", merged_task_info)
                connection.close()

                return {
                    'success': True,
                    'data': merged_task_info
                }
        except Exception as e:
            logger.error(f"获取任务详情失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取任务详情失败: {str(e)}'
            }

    def _get_tasks_list_by_id(self, task_id: int) -> Dict[str, Any]:
        """
        根据整数ID获取任务详情的内部实现

        Args:
            task_id (int): 任务ID

        Returns:
            Dict[str, Any]: 任务详情
        """
        connection = get_external_db_connection()
        if connection is None:
            logger.warning("数据库连接失败")
            return {
                'success': False,
                'message': '数据库连接失败'
            }

        try:
            with connection.cursor() as cursor:
                sql = """
                        SELECT 
                            task_id, task_desc, task_assigner_status, task_assigner_start_time, 
                            task_assigner_end_time, report_status, report_start_time, report_end_time,
                             project_id, map, result, area, task_height, task_type, task_str, 
                             create_time, plan_time, start_time, end_time, utm_zone, ori_message, pc_mac, 
                             task_ready, error_info
                        FROM task_info WHERE id = %s
                        """
                sql_alg_info = """
                        SELECT 
                            alg_task_id, project_id, task_id, airport_id, 
                            drone_id, camera_id, area, image_num, create_time, 
                            start_time, end_time, drone_status, data_collect_status, 
                            task_spliter_status, bdm_status, map_2d_status, infer_v2_status, 
                            infer_status, analysis_status, alt_map_status, result, 
                            data_collect_start_time, data_collect_end_time, task_spliter_start_time, 
                            task_spliter_end_time, bdm_start_time, bdm_end_time, map_2d_start_time, 
                            map_2d_end_time, infer_v2_start_time, infer_v2_end_time, infer_start_time, 
                            infer_end_time, analysis_start_time, analysis_end_time, alt_map_start_time, 
                            alt_map_end_time, sub_task_number, route_data, route_data_url, drone_start_time, 
                            drone_end_time, image_path, break_point, flight_id, map, utm_zone, airport_lat, 
                            airport_lon, airport_alt, pc_mac, forced_flight
                        FROM alg_task_info WHERE id = %s
                        """
                
                # 查询task_info表
                cursor.execute(sql, (task_id,))
                task = cursor.fetchone()
                task_columns = [desc[0] for desc in cursor.description] if cursor.description else []
                
                # 查询alg_task_info表
                cursor.execute(sql_alg_info, (task_id,))
                task_info = cursor.fetchone()
                task_info_columns = [desc[0] for desc in cursor.description] if cursor.description else []

                # 如果两个表都没有数据，则返回未找到
                if not task and not task_info:
                    connection.close()
                    return {
                        'success': False,
                        'message': '未找到指定任务'
                    }

                # 处理task_info数据
                task_dict = {}
                if task:
                    if isinstance(task, dict):
                        task_dict = task
                    else:
                        task_dict = dict(zip(task_columns, task))
                    
                # 处理alg_task_info数据
                task_dict_info = {}
                if task_info:
                    if isinstance(task_info, dict):
                        task_dict_info = task_info
                    else:
                        task_dict_info = dict(zip(task_info_columns, task_info))

                # 状态映射
                status_mapping = {
                    '-1': '待执行',
                    '1': '进行中',
                    '2': '已完成',
                    '3': '失败'
                }
                
                # 优先使用task_info表中的result字段
                result_value = task_dict.get('result') if task_dict.get('result') is not None else task_dict_info.get('result', '-1')
                task_dict['status'] = status_mapping.get(str(result_value), '未知')

                # 时间格式化
                time_fields = ['start_time', 'end_time', 'create_time']
                for field in time_fields:
                    # 优先处理task_info表中的时间字段
                    if task_dict.get(field) and hasattr(task_dict[field], 'strftime'):
                        task_dict[field] = task_dict[field].strftime('%Y-%m-%d %H:%M')
                    # 如果task_info中没有，则处理task_info_info表中的时间字段
                    elif task_dict_info.get(field) and hasattr(task_dict_info[field], 'strftime'):
                        task_dict_info[field] = task_dict_info[field].strftime('%Y-%m-%d %H:%M')
                        
                # 处理任务类型字段
                task_type_source = task_dict if task_dict.get('task_type') is not None else task_dict_info
                if task_type_source.get('task_type'):
                    try:
                        if isinstance(task_type_source['task_type'], str):
                            task_dict['task_types'] = json.loads(task_type_source['task_type'])
                        else:
                            task_dict['task_types'] = task_type_source['task_type']
                    except (json.JSONDecodeError, TypeError):
                        task_dict['task_types'] = [task_type_source['task_type']] if task_type_source['task_type'] else []
                else:
                    task_dict['task_types'] = []

                # 合并两个表的数据，task_info优先
                merged_task_info = {**task_dict_info, **task_dict}
                
                logger.info("任务列表详情数据: %s", merged_task_info)
                connection.close()

                return {
                    'success': True,
                    'data': merged_task_info
                }
        except Exception as e:
            logger.error(f"获取任务详情失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取任务详情失败: {str(e)}'
            }

# 全局任务仓库实例
task_repository = TaskRepository()
