# coding=utf-8
"""
计划数据访问层模块
处理计划相关的数据库操作
"""

import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import random
from ..models.database import get_local_db_connection

logger = logging.getLogger(__name__)


class PlanRepository:
    """计划数据访问类"""

    @staticmethod
    def get_all_plans() -> Dict[str, Any]:
        """
        获取所有计划
        
        Returns:
            Dict[str, Any]: 计划列表数据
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
                    id, plan_name, plan_type, area_name, execution_device, pc_mac, project_id, project_name,
                    start_time, end_time, statistic_period, polygon_coordinates,
                    task_types, remark, status, created_at, updated_at
                FROM construction_plans
                ORDER BY start_time DESC
                """
                cursor.execute(sql)
                plans = cursor.fetchall()

                plans_list = []
                for plan in plans:
                    if isinstance(plan, dict):
                        plan_dict = plan
                    else:
                        columns = [desc[0] for desc in cursor.description]
                        plan_dict = dict(zip(columns, plan))

                    status_mapping = {
                        '未开始': '待执行',
                        '进行中': '进行中',
                        '已结束': '已完成',
                        '已取消': '已取消'
                    }
                    plan_dict['status'] = status_mapping.get(plan_dict.get('status', '未开始'), '待执行')

                    if plan_dict['start_time']:
                        plan_dict['start_time'] = plan_dict['start_time'].strftime('%Y-%m-%d %H:%M')
                    if plan_dict['end_time']:
                        plan_dict['end_time'] = plan_dict['end_time'].strftime('%Y-%m-%d %H:%M')

                    if plan_dict['task_types']:
                        try:
                            if isinstance(plan_dict['task_types'], str):
                                plan_dict['task_types'] = json.loads(plan_dict['task_types'])
                        except (json.JSONDecodeError, TypeError):
                            pass
                    
                    # 将处理后的计划添加到列表中
                    plans_list.append(plan_dict)

            connection.close()

            return {
                'success': True,
                'data': plans_list
            }
        except Exception as e:
            logger.error(f"获取计划列表失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取计划列表失败: {str(e)}'
            }

    @staticmethod
    def create_plan(plan_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建新计划
        
        Args:
            plan_data (Dict[str, Any]): 计划数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败，无法保存计划")
            return {
                'success': False,
                'error': '数据库连接失败，无法保存计划'
            }

        try:
            logger.info("接收到的计划数据: %s", plan_data)

            required_fields = ['plan_name', 'plan_type', 'area_name', 'execution_device', 'start_time', 'end_time']
            for field in required_fields:
                # 检查字段是否存在且不为None
                if plan_data.get(field) is None:
                    logger.warning("缺少必填字段: %s", field)
                    return {
                        'success': False,
                        'error': f'缺少必填字段: {field}'
                    }
                # 对于execution_device字段，额外检查不能为空字符串
                if field == 'execution_device' and (not plan_data.get(field) or not plan_data.get(field).strip()):
                    logger.warning("字段 %s 不能为空", field)
                    return {
                        'success': False,
                        'error': f'字段 {field} 不能为空'
                    }

            status_mapping = {
                '待执行': '未开始',
                '进行中': '进行中',
                '已完成': '已结束',
                '已取消': '已取消'
            }
            db_status = status_mapping.get(plan_data.get('status', '待执行'), '未开始')

            polygon_coordinates = plan_data.get('polygon_coordinates', [])
            task_types = plan_data.get('task_types', [])
            statistic_period = plan_data.get('statistic_period', '天')

            insert_data = {
                'plan_name': plan_data['plan_name'],
                'plan_type': plan_data['plan_type'],
                'area_name': plan_data['area_name'],
                'execution_device': plan_data['execution_device'],
                'pc_mac': plan_data.get('pc_mac', ''),
                'project_id': plan_data.get('project_id', '0'),
                'project_name': plan_data.get('project_name', ''),
                'start_time': plan_data['start_time'],
                'end_time': plan_data['end_time'],
                'statistic_period': statistic_period,
                'polygon_coordinates': json.dumps(polygon_coordinates) if polygon_coordinates else None,
                'task_types': json.dumps(task_types) if task_types else None,
                'remark': plan_data.get('remark', ''),
                'status': db_status
            }

            logger.info("准备插入数据库的数据: %s", insert_data)

            with connection.cursor() as cursor:
                sql = """
                INSERT INTO construction_plans 
                (plan_name, plan_type, area_name, execution_device, pc_mac, project_id, project_name,
                 start_time, end_time, statistic_period, polygon_coordinates, task_types, remark, status)
                VALUES 
                (%(plan_name)s, %(plan_type)s, %(area_name)s, %(execution_device)s, %(pc_mac)s, %(project_id)s, %(project_name)s,
                 %(start_time)s, %(end_time)s, %(statistic_period)s, %(polygon_coordinates)s, %(task_types)s, %(remark)s, %(status)s)
                """
                cursor.execute(sql, insert_data)
                plan_id = cursor.lastrowid

                task_ids = []
                # 修复时间格式解析问题
                try:
                    # 尝试多种时间格式解析
                    start_time_formats = ['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M']
                    end_time_formats = ['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M']
                    
                    start_time = None
                    end_time = None
                    
                    for fmt in start_time_formats:
                        try:
                            start_time = datetime.strptime(plan_data['start_time'], fmt)
                            break
                        except ValueError:
                            continue
                    
                    for fmt in end_time_formats:
                        try:
                            end_time = datetime.strptime(plan_data['end_time'], fmt)
                            break
                        except ValueError:
                            continue
                    
                    if start_time is None or end_time is None:
                        raise ValueError("无法解析时间格式")
                        
                    logger.info("解析后的时间: 开始时间=%s, 结束时间=%s", start_time, end_time)
                except ValueError as ve:
                    logger.error(f"时间格式解析失败: {ve}")
                    connection.rollback()
                    connection.close()
                    return {
                        'success': False,
                        'error': f'时间格式解析失败: {str(ve)}'
                    }

                if statistic_period == '天':
                    current_date = start_time.date()
                    end_date = end_time.date()
                    while current_date <= end_date:
                        task_start = datetime.combine(current_date, start_time.time())
                        task_end = datetime.combine(current_date, end_time.time())
                        random_digits = ''.join([str(random.randint(0, 9)) for _ in range(19)])
                        task_id_value = f"000000-{random_digits}"
                        task_data = {
                            'plan_id': plan_id,
                            'task_id': task_id_value,  # 添加task_id
                            'task_name': f"{plan_data['plan_name']}-{current_date.strftime('%Y-%m-%d')}",
                            'plan_type': plan_data['plan_type'],
                            'area_name': plan_data['area_name'],
                            'execution_device': plan_data['execution_device'],
                            'pc_mac': plan_data.get('pc_mac', ''),
                            'project_id': plan_data.get('project_id', '0'),
                            'project_name': plan_data.get('project_name', ''),
                            'start_time': task_start.strftime('%Y-%m-%d %H:%M:%S'),
                            'end_time': task_end.strftime('%Y-%m-%d %H:%M:%S'),
                            'polygon_coordinates': json.dumps(polygon_coordinates) if polygon_coordinates else None,
                            'task_types': json.dumps(task_types) if task_types else None,
                            'remark': plan_data.get('remark', ''),
                            'status': '未开始'
                        }

                        task_sql = """
                        INSERT INTO construction_tasks 
                        (plan_id, task_id, task_name, plan_type, area_name, execution_device, pc_mac, project_id, project_name,
                         start_time, end_time, polygon_coordinates, task_types, remark, status)
                        VALUES 
                        (%(plan_id)s, %(task_id)s, %(task_name)s, %(plan_type)s, %(area_name)s, %(execution_device)s, %(pc_mac)s, %(project_id)s, %(project_name)s,
                         %(start_time)s, %(end_time)s, %(polygon_coordinates)s, %(task_types)s, %(remark)s, %(status)s)
                        """
                        cursor.execute(task_sql, task_data)
                        task_ids.append(cursor.lastrowid)
                        current_date = current_date + timedelta(days=1)

                elif statistic_period == '周':
                    current_start = start_time
                    while current_start < end_time:
                        current_end = min(current_start + timedelta(days=7), end_time)
                        # 生成task_id，使用开始日期作为标识
                        random_digits = ''.join([str(random.randint(0, 9)) for _ in range(19)])
                        task_id_value = f"000000-{random_digits}"

                        task_data = {
                            'plan_id': plan_id,
                            'task_id': task_id_value,  # 添加task_id
                            'task_name': f"{plan_data['plan_name']}-周任务",
                            'plan_type': plan_data['plan_type'],
                            'area_name': plan_data['area_name'],
                            'execution_device': plan_data['execution_device'],
                            'pc_mac': plan_data.get('pc_mac', ''),
                            'project_id': plan_data.get('project_id', '0'),
                            'project_name': plan_data.get('project_name', ''),
                            'start_time': current_start.strftime('%Y-%m-%d %H:%M:%S'),
                            'end_time': current_end.strftime('%Y-%m-%d %H:%M:%S'),
                            'polygon_coordinates': json.dumps(polygon_coordinates) if polygon_coordinates else None,
                            'task_types': json.dumps(task_types) if task_types else None,
                            'remark': plan_data.get('remark', ''),
                            'status': '未开始'
                        }

                        task_sql = """
                        INSERT INTO construction_tasks 
                        (plan_id, task_id, task_name, plan_type, area_name, execution_device, pc_mac, project_id, project_name,
                         start_time, end_time, polygon_coordinates, task_types, remark, status)
                        VALUES 
                        (%(plan_id)s, %(task_id)s, %(task_name)s, %(plan_type)s, %(area_name)s, %(execution_device)s, %(pc_mac)s, %(project_id)s, %(project_name)s,
                         %(start_time)s, %(end_time)s, %(polygon_coordinates)s, %(task_types)s, %(remark)s, %(status)s)
                        """
                        cursor.execute(task_sql, task_data)
                        task_ids.append(cursor.lastrowid)
                        current_start = current_end

                elif statistic_period == '月':
                    current_start = start_time
                    while current_start < end_time:
                        if current_start.month == 12:
                            next_year = current_start.year + 1
                            next_month = 1
                        else:
                            next_year = current_start.year
                            next_month = current_start.month + 1
                        
                        # 计算下一个月的相同日期，如果不存在则取最后一天
                        try:
                            current_end = current_start.replace(year=next_year, month=next_month)
                        except ValueError:
                            # 处理月末日期问题，如1月31日加一个月应该是2月28日/29日
                            if next_month == 2:
                                # 2月特殊情况
                                if (next_year % 4 == 0 and next_year % 100 != 0) or (next_year % 400 == 0):
                                    # 闰年2月29日
                                    current_end = current_start.replace(year=next_year, month=next_month, day=29)
                                else:
                                    # 平年2月28日
                                    current_end = current_start.replace(year=next_year, month=next_month, day=28)
                            else:
                                # 其他月份最后一天
                                last_day = 30 if next_month in [4, 6, 9, 11] else 31
                                current_end = current_start.replace(year=next_year, month=next_month, day=last_day)
                        
                        current_end = min(current_end, end_time)
                        
                        # 生成task_id，使用年月作为标识
                        random_digits = ''.join([str(random.randint(0, 9)) for _ in range(19)])
                        task_id_value = f"000000-{random_digits}"
                        task_id_month = task_id_value
                        task_data = {
                            'plan_id': plan_id,
                            'task_id': f"{plan_id}-M{task_id_month}",  # 添加task_id
                            'task_name': f"{plan_data['plan_name']}-月任务",
                            'plan_type': plan_data['plan_type'],
                            'area_name': plan_data['area_name'],
                            'execution_device': plan_data['execution_device'],
                            'pc_mac': plan_data.get('pc_mac', ''),
                            'project_id': plan_data.get('project_id', '0'),
                            'project_name': plan_data.get('project_name', ''),
                            'start_time': current_start.strftime('%Y-%m-%d %H:%M:%S'),
                            'end_time': current_end.strftime('%Y-%m-%d %H:%M:%S'),
                            'polygon_coordinates': json.dumps(polygon_coordinates) if polygon_coordinates else None,
                            'task_types': json.dumps(task_types) if task_types else None,
                            'remark': plan_data.get('remark', ''),
                            'status': '未开始'
                        }

                        task_sql = """
                        INSERT INTO construction_tasks 
                        (plan_id, task_id, task_name, plan_type, area_name, execution_device, pc_mac, project_id, project_name,
                         start_time, end_time, polygon_coordinates, task_types, remark, status)
                        VALUES 
                        (%(plan_id)s, %(task_id)s, %(task_name)s, %(plan_type)s, %(area_name)s, %(execution_device)s, %(pc_mac)s, %(project_id)s, %(project_name)s,
                         %(start_time)s, %(end_time)s, %(polygon_coordinates)s, %(task_types)s, %(remark)s, %(status)s)
                        """
                        cursor.execute(task_sql, task_data)
                        task_ids.append(cursor.lastrowid)
                        current_start = current_end

            connection.commit()
            connection.close()
            
            logger.info("计划保存成功，计划ID: %s，创建的任务ID列表: %s", plan_id, task_ids)

            return {
                'success': True,
                'data': {
                    'plan_id': plan_id,
                    'task_ids': task_ids
                }
            }
        except Exception as e:
            logger.error(f"保存计划出错: {e}", exc_info=True)
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'error': f'保存计划失败: {str(e)}'
            }

    @staticmethod
    def get_plan_by_id(plan_id: int) -> Dict[str, Any]:
        """
        根据ID获取计划详情
        
        Args:
            plan_id (int): 计划ID
            
        Returns:
            Dict[str, Any]: 计划详情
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
                    id, plan_name, plan_type, area_name, execution_device, pc_mac, project_id, project_name,
                    start_time, end_time, statistic_period, polygon_coordinates,
                    task_types, remark, status, created_at, updated_at
                FROM construction_plans WHERE id = %s
                """
                cursor.execute(sql, (plan_id,))
                plan = cursor.fetchone()

                if not plan:
                    connection.close()
                    return {
                        'success': False,
                        'message': '未找到指定计划'
                    }

                if isinstance(plan, dict):
                    plan_dict = plan
                else:
                    columns = [desc[0] for desc in cursor.description]
                    plan_dict = dict(zip(columns, plan))

                status_mapping = {
                    '未开始': '待执行',
                    '进行中': '进行中',
                    '已结束': '已完成',
                    '已取消': '已取消'
                }
                plan_dict['status'] = status_mapping.get(plan_dict.get('status', '未开始'), '待执行')

                if plan_dict['start_time']:
                    plan_dict['start_time'] = plan_dict['start_time'].strftime('%Y-%m-%d %H:%M')
                if plan_dict['end_time']:
                    plan_dict['end_time'] = plan_dict['end_time'].strftime('%Y-%m-%d %H:%M')

                if plan_dict['task_types']:
                    try:
                        if isinstance(plan_dict['task_types'], str):
                            plan_dict['task_types'] = json.loads(plan_dict['task_types'])
                    except (json.JSONDecodeError, TypeError):
                        pass

            connection.close()

            return {
                'success': True,
                'data': plan_dict
            }
        except Exception as e:
            logger.error(f"获取计划详情失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取计划详情失败: {str(e)}'
            }

    @staticmethod
    def update_plan(plan_id: int, plan_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新计划
        
        Args:
            plan_id (int): 计划ID
            plan_data (Dict[str, Any]): 计划数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败，无法更新计划")
            return {
                'success': False,
                'message': '数据库连接失败，无法更新计划'
            }

        try:
            logger.info("接收到的计划更新数据: %s", plan_data)

            status_mapping = {
                '待执行': '未开始',
                '进行中': '进行中',
                '已完成': '已结束',
                '已取消': '已取消'
            }
            db_status = status_mapping.get(plan_data.get('status', '待执行'), '未开始')

            polygon_coordinates = plan_data.get('polygon_coordinates', [])
            if isinstance(polygon_coordinates, str):
                try:
                    polygon_coordinates = json.loads(polygon_coordinates)
                except (json.JSONDecodeError, TypeError):
                    polygon_coordinates = []

            task_types = plan_data.get('task_types', [])
            if isinstance(task_types, str):
                try:
                    task_types = json.loads(task_types)
                except (json.JSONDecodeError, TypeError):
                    task_types = []

            statistic_period = plan_data.get('statistic_period', '天')

            update_data = {
                'plan_name': plan_data.get('plan_name'),
                'plan_type': plan_data.get('plan_type'),
                'area_name': plan_data.get('area_name'),
                'execution_device': plan_data.get('execution_device'),
                'pc_mac': plan_data.get('pc_mac', ''),
                'project_id': plan_data.get('project_id', '0'),
                'project_name': plan_data.get('project_name', ''),
                'start_time': plan_data.get('start_time'),
                'end_time': plan_data.get('end_time'),
                'statistic_period': statistic_period,
                'polygon_coordinates': json.dumps(polygon_coordinates) if polygon_coordinates else None,
                'task_types': json.dumps(task_types) if task_types else None,
                'remark': plan_data.get('remark', ''),
                'status': db_status,
                'plan_id': plan_id
            }

            with connection.cursor() as cursor:
                sql = """
                UPDATE construction_plans SET
                    plan_name = %(plan_name)s,
                    plan_type = %(plan_type)s,
                    area_name = %(area_name)s,
                    execution_device = %(execution_device)s,
                    pc_mac = %(pc_mac)s,
                    project_id = %(project_id)s,
                    project_name = %(project_name)s,
                    start_time = %(start_time)s,
                    end_time = %(end_time)s,
                    statistic_period = %(statistic_period)s,
                    polygon_coordinates = %(polygon_coordinates)s,
                    task_types = %(task_types)s,
                    remark = %(remark)s,
                    status = %(status)s
                WHERE id = %(plan_id)s
                """
                cursor.execute(sql, update_data)

            connection.commit()
            connection.close()

            return {
                'success': True,
                'message': '计划更新成功'
            }
        except Exception as e:
            logger.error(f"更新计划出错: {e}")
            connection.rollback()
            connection.close()
            return {
                'success': False,
                'message': f'更新计划失败: {str(e)}'
            }

    @staticmethod
    def delete_plan(plan_id: int) -> Dict[str, Any]:
        """
        删除计划
        
        Args:
            plan_id (int): 计划ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败，无法删除计划")
            return {
                'success': False,
                'message': '数据库连接失败，无法删除计划'
            }

        try:
            with connection.cursor() as cursor:
                task_sql = "DELETE FROM construction_tasks WHERE plan_id = %s"
                cursor.execute(task_sql, (plan_id,))

                sql = "DELETE FROM construction_plans WHERE id = %s"
                cursor.execute(sql, (plan_id,))

            connection.commit()
            connection.close()

            return {
                'success': True,
                'message': '计划删除成功'
            }
        except Exception as e:
            logger.error(f"删除计划出错: {e}")
            connection.rollback()
            connection.close()
            return {
                'success': False,
                'message': f'删除计划失败: {str(e)}'
            }


# 全局计划仓库实例
plan_repository = PlanRepository()