# coding=utf-8
"""
项目数据访问层模块
处理项目相关的数据库操作
"""

import logging
from typing import List, Dict, Any, Optional
import pymysql

from ..models.database import get_local_db_connection, get_external_db_connection

logger = logging.getLogger(__name__)


class ProjectRepository:
    """项目数据访问类"""

    @staticmethod
    def get_all_projects() -> Dict[str, Any]:
        """
        获取所有项目
        
        Returns:
            Dict[str, Any]: 项目列表数据
        """
        # 尝试外部数据库连接
        external_connection = get_local_db_connection()
        if external_connection is not None:
            try:
                with external_connection.cursor(pymysql.cursors.DictCursor) as cursor:
                    cursor.execute("SELECT * FROM project_data ORDER BY id DESC")
                    projects = cursor.fetchall()
                external_connection.close()

                return {
                    'success': True,
                    'data': projects,
                    'source': 'external'
                }
            except Exception as e:
                logger.error(f"从外部数据库获取项目列表失败: {e}")
                external_connection.close()


    @staticmethod
    def create_project(project_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建项目
        
        Args:
            project_data (Dict[str, Any]): 项目数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        external_connection = get_local_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
        if connection is None:
            logger.warning("数据库连接失败，无法创建项目")
            return {
                'success': False,
                'message': '数据库连接失败，无法创建项目'
            }

        try:
            with connection.cursor() as cursor:
                sql = """
                INSERT INTO project_data 
                (project_name, project_id, map_name, description, longitude, latitude)
                VALUES 
                (%(project_name)s, %(project_id)s, %(map_name)s, %(description)s, %(longitude)s, %(latitude)s)
                """
                cursor.execute(sql, project_data)
                project_id = cursor.lastrowid

            connection.commit()
            connection.close()

            return {
                'success': True,
                'data': {
                    'id': project_id
                }
            }
        except Exception as e:
            logger.error(f"创建项目出错: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'创建项目失败: {str(e)}'
            }

    @staticmethod
    def get_project_by_id(project_id: int) -> Dict[str, Any]:
        """
        获取单个项目详情
        
        Args:
            project_id (int): 项目ID
            
        Returns:
            Dict[str, Any]: 项目详情
        """
        # 尝试外部数据库连接
        external_connection = get_local_db_connection()
        if external_connection is not None:
            try:
                with external_connection.cursor(pymysql.cursors.DictCursor) as cursor:
                    cursor.execute("SELECT * FROM project_data WHERE id = %s", (project_id,))
                    project = cursor.fetchone()

                    if project:
                        external_connection.close()
                        return {
                            'success': True,
                            'data': project,
                            'source': 'external'
                        }
                external_connection.close()
            except Exception as e:
                logger.error(f"从外部数据库获取项目详情失败: {e}")
                external_connection.close()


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
        external_connection = get_local_db_connection()
        connection = external_connection
        
        if connection is None:
            logger.warning("数据库连接失败，无法更新项目")
            return {
                'success': False,
                'message': '数据库连接失败，无法更新项目'
            }

        try:
            with connection.cursor() as cursor:
                update_fields = {k: v for k, v in project_data.items() if k != 'id'}
                if not update_fields:
                    connection.close()
                    return {
                        'success': False,
                        'message': '没有需要更新的字段'
                    }

                valid_fields = {k: v for k, v in update_fields.items() if k in [
                    'project_name', 'project_id', 'map_name', 'description', 'longitude', 'latitude'
                ]}

                set_clause = ", ".join([f"{key} = %({key})s" for key in valid_fields.keys()])
                sql = f"UPDATE project_data SET {set_clause} WHERE id = %(id)s"
                update_fields['id'] = project_id

                cursor.execute(sql, update_fields)
            connection.close()

            return {
                'success': True,
                'message': '项目更新成功'
            }
        except Exception as e:
            logger.error(f"更新项目失败: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'更新项目失败: {str(e)}'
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
        external_connection = get_local_db_connection()
        connection = external_connection
        
        if connection is None:
            logger.warning("数据库连接失败，无法删除项目")
            return {
                'success': False,
                'message': '数据库连接失败，无法删除项目'
            }

        try:
            with connection.cursor() as cursor:
                sql = "DELETE FROM project_data WHERE id = %s"
                cursor.execute(sql, (project_id,))
            connection.close()

            return {
                'success': True,
                'message': '项目删除成功'
            }
        except Exception as e:
            logger.error(f"删除项目失败: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'删除项目失败: {str(e)}'
            }


# 全局项目仓库实例
project_repository = ProjectRepository()