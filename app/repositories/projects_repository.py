# coding=utf-8
"""
项目数据访问层模块
处理项目相关的数据库操作
"""

import logging
from typing import List, Dict, Any, Optional

from ..models.database import get_local_db_connection, get_external_db_connection

logger = logging.getLogger(__name__)


class ProjectRepository:
    """项目数据访问类"""

    @staticmethod
    def get_all_projects() -> Dict[str, Any]:
        """
        获取所有项目信息
        
        Returns:
            Dict[str, Any]: 项目列表数据
        """
        # 尝试外部数据库连接
        external_connection = get_external_db_connection()
        if external_connection is not None:
            try:
                with external_connection.cursor() as cursor:
                    cursor.execute("SELECT * FROM projects")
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

        # 尝试本地数据库连接
        connection = get_local_db_connection()
        if connection is None:
            return {
                'success': False,
                'message': '数据库连接失败'
            }

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM projects")
                projects = cursor.fetchall()
            connection.close()

            return {
                'success': True,
                'data': projects,
                'source': 'local'
            }
        except Exception as e:
            logger.error(f"获取项目列表失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取项目列表失败: {str(e)}'
            }

    @staticmethod
    def get_project_by_id(project_id: int) -> Dict[str, Any]:
        """
        根据ID获取项目信息
        
        Args:
            project_id (int): 项目ID
            
        Returns:
            Dict[str, Any]: 项目详情
        """
        # 尝试外部数据库连接
        external_connection = get_external_db_connection()
        if external_connection is not None:
            try:
                with external_connection.cursor() as cursor:
                    cursor.execute("SELECT * FROM projects WHERE id = %s", (project_id,))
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

        # 尝试本地数据库连接
        connection = get_local_db_connection()
        if connection is None:
            return {
                'success': False,
                'message': '数据库连接失败'
            }

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM projects WHERE id = %s", (project_id,))
                project = cursor.fetchone()

                if not project:
                    connection.close()
                    return {
                        'success': False,
                        'message': '未找到指定项目'
                    }
            connection.close()

            return {
                'success': True,
                'data': project,
                'source': 'local'
            }
        except Exception as e:
            logger.error(f"获取项目详情失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取项目详情失败: {str(e)}'
            }

    @staticmethod
    def create_project(project_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建项目
        
        Args:
            project_data (Dict[str, Any]): 项目数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        external_connection = get_external_db_connection()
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
                INSERT INTO projects 
                (name, description, status, created_at, updated_at)
                VALUES 
                (%(name)s, %(description)s, %(status)s, %(created_at)s, %(updated_at)s)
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
    def update_project(project_id: int, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新项目
        
        Args:
            project_id (int): 项目ID
            project_data (Dict[str, Any]): 项目数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        external_connection = get_external_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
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
                    'name', 'description', 'status', 'created_at', 'updated_at'
                ]}

                set_clause = ", ".join([f"{key} = %({key})s" for key in valid_fields.keys()])
                sql = f"UPDATE projects SET {set_clause} WHERE id = %(id)s"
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
        external_connection = get_external_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
        if connection is None:
            logger.warning("数据库连接失败，无法删除项目")
            return {
                'success': False,
                'message': '数据库连接失败，无法删除项目'
            }

        try:
            with connection.cursor() as cursor:
                sql = "DELETE FROM projects WHERE id = %s"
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