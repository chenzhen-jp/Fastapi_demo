# coding=utf-8
"""
航线数据访问层模块
处理航线相关的数据库操作
"""

import logging
import os
import glob
import json
import subprocess
import sys
from typing import List, Dict, Any, Optional

from ..models.database import get_local_db_connection, get_external_db_connection
from ..utils.helpers import get_json_main_test, create_task_table_if_not_exists, create_database_if_not_exists, \
    get_json_main_test
from ..utils.pymongodb_database import main_process

logger = logging.getLogger(__name__)


class RouteRepository:
    """航线数据访问类"""

    @staticmethod
    def get_drone_info() -> Dict[str, Any]:
        """
        获取无人机信息
        
        Returns:
            Dict[str, Any]: 无人机信息
        """
        get_json_main_test()
        main_process()
        # 检查文件是否存在
        if not os.path.exists('paired_model_data.json'):
            logger.warning("paired_model_data.json 文件不存在，创建默认空文件")
            # 创建一个空的默认文件
            default_data = {"paired_models": []}
            with open('paired_model_data.json', 'w', encoding='utf-8') as f:
                json.dump(default_data, f, ensure_ascii=False, indent=2)
            return default_data

        try:
            with open('paired_model_data.json', 'r', encoding='utf-8') as f:
                drone_info = json.load(f)
                print(drone_info)
            return drone_info
        except Exception as e:
            logger.error(f"读取 paired_model_data.json 文件时出错: {e}")
            return {"paired_models": []}

    @staticmethod
    def generate_route_for_drone(drone_id: str) -> bool:
        """
        为指定无人机生成航线文件
        
        Args:
            drone_id (str): 无人机ID
            
        Returns:
            bool: 生成结果
        """
        try:
            # 确保route_file目录存在
            route_file_dir = os.path.join(os.getcwd(), 'route_file')
            if not os.path.exists(route_file_dir):
                os.makedirs(route_file_dir)
            drone_info = RouteRepository.get_drone_info()
            drone_info_value = drone_info.get('paired_models', [])
            print(f"无人机信息: {drone_info_value}")

            # 如果没有找到配对的无人机信息，记录日志并返回False
            if not drone_info_value:
                logger.warning(f"未找到任何无人机配对信息，无法为 {drone_id} 生成航线")
                return False

            # 查找指定的无人机
            for i in range(len(drone_info_value)):
                if drone_info_value[i].get('drone_id') == drone_id:  # 修复：使用索引访问列表元素
                    drone_path = drone_info_value[i].get('model_3d', '')  # 修复：使用索引访问列表元素
                    # 确保drone_path不是None
                    if drone_path is None:
                        drone_path = ''
                    # 调用route.py脚本生成航线文件
                    script_path = os.path.join(os.getcwd(), 'app', 'utils', 'route.py')
                    if os.path.exists(script_path):
                        # 使用Python解释器运行脚本，设置编码为utf-8以避免编码问题
                        result = subprocess.run([
                            sys.executable, script_path, drone_id, drone_path
                        ], capture_output=True, text=True, cwd=os.getcwd(), encoding='utf-8')

                        logger.info(f"为无人机 {drone_id} 生成航线文件，返回码: {result.returncode}")
                        if result.stdout:
                            logger.info(f"标准输出: {result.stdout}")
                        if result.stderr:
                            logger.info(f"错误输出: {result.stderr}")

                        if result.returncode == 0:
                            logger.info(f"为无人机 {drone_id} 生成航线文件成功")
                            return True
                        else:
                            logger.error(f"为无人机 {drone_id} 生成航线文件失败: {result.stderr}")
                            return False
                    else:
                        logger.error(f"route.py 脚本不存在: {script_path}")
                        return False
                logger.warning(f"未找到无人机 {drone_id} 的信息")
            return False
        except Exception as e:
            logger.error(f"生成航线文件时出错: {e}")
            import traceback
            traceback.print_exc()
            return False

    @staticmethod
    def get_latest_routes(drone_id: Optional[str] = None, drone_ids: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        从route_file目录获取最新航线数据，支持按无人机ID生成航线
        
        Args:
            drone_id (Optional[str]): 单个无人机ID
            drone_ids (Optional[List[str]]): 多个无人机ID列表
            
        Returns:
            Dict[str, Any]: 航线数据
        """
        try:
            # 处理查询参数
            if drone_ids is None:
                drone_ids = []
                
            # 如果有单个无人机ID参数，添加到列表中
            if drone_id:
                drone_ids.append(drone_id)
                
            logger.info(f"无人机ID列表: {drone_ids}")
            logger.info(f"无人机ID: {drone_id}")

            # 如果指定了无人机ID，则先生成对应的航线文件
            if drone_ids:
                for did in drone_ids:
                    logger.info(f"为无人机 {did} 生成航线文件")
                    RouteRepository.generate_route_for_drone(did)

            route_file_dir = os.path.join(os.getcwd(), 'route_file')

            # 检查route_file目录是否存在
            if not os.path.exists(route_file_dir):
                logger.warning("route_file目录不存在")
                return {
                    "routes": []
                }

            # 获取所有JSON文件
            json_files = glob.glob(os.path.join(route_file_dir, "*.json"))

            if not json_files:
                logger.info("route_file目录中没有找到JSON文件")
                return {
                    "routes": []
                }

            routes = []

            # 读取所有JSON文件
            for json_file in json_files:
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        route_data = json.load(f)

                    # 根据文件名提取无人机ID
                    filename = os.path.basename(json_file)
                    file_drone_id = filename.replace('_route.json', '') if '_route.json' in filename else filename.replace(
                        '.json', '')

                    # 如果指定了无人机ID，进行筛选
                    if drone_ids and file_drone_id not in drone_ids:
                        continue

                    # 如果JSON文件直接包含航线数据（不是包装在routes数组中）
                    if 'waypoints' in route_data or 'coordinates' in route_data:
                        # 添加无人机ID作为航线名称的一部分
                        if 'name' not in route_data:
                            route_data['name'] = f"航线-{file_drone_id}"
                        # 提取坐标数据用于地图定位
                        if 'waypoints' in route_data:
                            coordinates = [[wp.get('longitude', 0), wp.get('latitude', 0)] for wp in route_data['waypoints'] if 'longitude' in wp and 'latitude' in wp]
                            route_data['coordinates'] = coordinates
                        routes.append(route_data)
                    # 如果JSON文件包含routes数组
                    elif 'routes' in route_data and isinstance(route_data['routes'], list):
                        # 筛选航线数组中的每条航线
                        filtered_routes = []
                        for route in route_data['routes']:
                            route_name = route.get('name', '')
                            # 如果指定了无人机ID，检查航线名称是否包含无人机ID
                            if not drone_ids or any(did in route_name for did in drone_ids) or file_drone_id in drone_ids:
                                # 提取坐标数据用于地图定位
                                if 'waypoints' in route:
                                    coordinates = [[wp.get('longitude', 0), wp.get('latitude', 0)] for wp in route['waypoints'] if 'longitude' in wp and 'latitude' in wp]
                                    route['coordinates'] = coordinates
                                filtered_routes.append(route)
                        routes.extend(filtered_routes)
                    # 其他情况，将整个数据作为一个航线
                    else:
                        route_data['name'] = route_data.get('name', f"航线-{file_drone_id}")
                        # 如果指定了无人机ID，进行筛选
                        if not drone_ids or file_drone_id in drone_ids:
                            routes.append(route_data)

                except json.JSONDecodeError as e:
                    logger.error(f"解析JSON文件失败 {json_file}: {e}")
                    continue
                except Exception as e:
                    logger.error(f"读取文件失败 {json_file}: {e}")
                    continue

            logger.info(f"成功加载 {len(routes)} 条航线数据")
            return {
                "routes": routes
            }

        except Exception as e:
            logger.error(f"获取航线数据失败: {e}")
            return {
                "routes": [],
                "error": str(e)
            }

    @staticmethod
    def create_route(route_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建航线
        
        Args:
            route_data (Dict[str, Any]): 航线数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        external_connection = get_external_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
        if connection is None:
            logger.warning("数据库连接失败，无法创建航线")
            return {
                'success': False,
                'message': '数据库连接失败，无法创建航线'
            }

        try:
            with connection.cursor() as cursor:
                sql = """
                INSERT INTO route_data 
                (name, drone_id, waypoints, options)
                VALUES 
                (%(name)s, %(drone_id)s, %(waypoints)s, %(options)s)
                """
                cursor.execute(sql, route_data)
                route_id = cursor.lastrowid

            connection.commit()
            connection.close()

            return {
                'success': True,
                'data': {
                    'id': route_id
                }
            }
        except Exception as e:
            logger.error(f"创建航线出错: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'创建航线失败: {str(e)}'
            }

    @staticmethod
    def get_route_by_id(route_id: int) -> Dict[str, Any]:
        """
        获取单个航线详情
        
        Args:
            route_id (int): 航线ID
            
        Returns:
            Dict[str, Any]: 航线详情
        """
        # 尝试外部数据库连接
        external_connection = get_external_db_connection()
        if external_connection is not None:
            try:
                with external_connection.cursor() as cursor:
                    cursor.execute("SELECT * FROM route_data WHERE id = %s", (route_id,))
                    route = cursor.fetchone()

                    if route:
                        external_connection.close()
                        return {
                            'success': True,
                            'data': route,
                            'source': 'external'
                        }
                external_connection.close()
            except Exception as e:
                logger.error(f"从外部数据库获取航线详情失败: {e}")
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
                cursor.execute("SELECT * FROM route_data WHERE id = %s", (route_id,))
                route = cursor.fetchone()

                if not route:
                    connection.close()
                    return {
                        'success': False,
                        'message': '未找到指定航线'
                    }
            connection.close()

            return {
                'success': True,
                'data': route,
                'source': 'local'
            }
        except Exception as e:
            logger.error(f"获取航线详情失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取航线详情失败: {str(e)}'
            }

    @staticmethod
    def update_route(route_id: int, route_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新航线
        
        Args:
            route_id (int): 航线ID
            route_data (Dict[str, Any]): 航线数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        external_connection = get_external_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
        if connection is None:
            logger.warning("数据库连接失败，无法更新航线")
            return {
                'success': False,
                'message': '数据库连接失败，无法更新航线'
            }

        try:
            with connection.cursor() as cursor:
                update_fields = {k: v for k, v in route_data.items() if k != 'id'}
                if not update_fields:
                    connection.close()
                    return {
                        'success': False,
                        'message': '没有需要更新的字段'
                    }

                valid_fields = {k: v for k, v in update_fields.items() if k in [
                    'name', 'drone_id', 'waypoints', 'options'
                ]}

                set_clause = ", ".join([f"{key} = %({key})s" for key in valid_fields.keys()])
                sql = f"UPDATE route_data SET {set_clause} WHERE id = %(id)s"
                update_fields['id'] = route_id

                cursor.execute(sql, update_fields)
            connection.close()

            return {
                'success': True,
                'message': '航线更新成功'
            }
        except Exception as e:
            logger.error(f"更新航线失败: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'更新航线失败: {str(e)}'
            }

    @staticmethod
    def delete_route(route_id: int) -> Dict[str, Any]:
        """
        删除航线
        
        Args:
            route_id (int): 航线ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        external_connection = get_external_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
        if connection is None:
            logger.warning("数据库连接失败，无法删除航线")
            return {
                'success': False,
                'message': '数据库连接失败，无法删除航线'
            }

        try:
            with connection.cursor() as cursor:
                sql = "DELETE FROM route_data WHERE id = %s"
                cursor.execute(sql, (route_id,))
            connection.close()

            return {
                'success': True,
                'message': '航线删除成功'
            }
        except Exception as e:
            logger.error(f"删除航线失败: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'删除航线失败: {str(e)}'
            }


    @staticmethod
    def get_all_routes() -> Dict[str, Any]:
        """
        获取所有航线信息
        
        Returns:
            Dict[str, Any]: 航线列表数据
        """
        # 尝试外部数据库连接
        external_connection = get_external_db_connection()
        if external_connection is not None:
            try:
                with external_connection.cursor() as cursor:
                    cursor.execute("SELECT * FROM route_data")
                    routes = cursor.fetchall()

                external_connection.close()
                return {
                    'success': True,
                    'data': routes,
                    'source': 'external'
                }
            except Exception as e:
                logger.error(f"从外部数据库获取航线列表失败: {e}")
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
                cursor.execute("SELECT * FROM route_data")
                routes = cursor.fetchall()
            connection.close()

            return {
                'success': True,
                'data': routes,
                'source': 'local'
            }
        except Exception as e:
            logger.error(f"获取航线列表失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取航线列表失败: {str(e)}'
            }

    @staticmethod
    def delete_routes_batch(route_ids: List[int]) -> Dict[str, Any]:
        """
        批量删除航线
        
        Args:
            route_ids (List[int]): 航线ID列表
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        external_connection = get_external_db_connection()
        connection = external_connection if external_connection is not None else get_local_db_connection()
        
        if connection is None:
            logger.warning("数据库连接失败，无法批量删除航线")
            return {
                'success': False,
                'message': '数据库连接失败，无法批量删除航线'
            }

        try:
            if not route_ids:
                return {
                    'success': False,
                    'message': '未提供要删除的航线ID'
                }

            placeholders = ','.join(['%s'] * len(route_ids))
            sql = f"DELETE FROM route_data WHERE id IN ({placeholders})"

            with connection.cursor() as cursor:
                cursor.execute(sql, route_ids)
            connection.close()

            return {
                'success': True,
                'message': f'成功删除 {len(route_ids)} 条航线'
            }
        except Exception as e:
            logger.error(f"批量删除航线失败: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'批量删除航线失败: {str(e)}'
            }

    @staticmethod
    def get_route_files() -> Dict[str, Any]:
        """
        获取航线文件列表
        
        Returns:
            Dict[str, Any]: 航线文件列表数据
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
                cursor.execute("SELECT * FROM route_files ORDER BY id DESC")
                files = cursor.fetchall()
            connection.close()
            return {
                'success': True,
                'data': files
            }
        except Exception as e:
            logger.error(f"获取航线文件列表失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取航线文件列表失败: {str(e)}'
            }

    @staticmethod
    def get_route_file_by_id(file_id: int) -> Dict[str, Any]:
        """
        根据ID获取航线文件
        
        Args:
            file_id (int): 航线文件ID
            
        Returns:
            Dict[str, Any]: 航线文件详情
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
                cursor.execute("SELECT * FROM route_files WHERE id = %s", (file_id,))
                file = cursor.fetchone()
            connection.close()
            
            if file:
                return {
                    'success': True,
                    'data': file
                }
            else:
                return {
                    'success': False,
                    'message': '未找到指定航线文件'
                }
        except Exception as e:
            logger.error(f"获取航线文件详情失败: {e}")
            connection.close()
            return {
                'success': False,
                'message': f'获取航线文件详情失败: {str(e)}'
            }

    @staticmethod
    def create_route_file(file_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建航线文件
        
        Args:
            file_data (Dict[str, Any]): 航线文件数据
            
        Returns:
            Dict[str, Any]: 创建结果
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败，无法创建航线文件")
            return {
                'success': False,
                'message': '数据库连接失败，无法创建航线文件'
            }

        try:
            with connection.cursor() as cursor:
                sql = """
                INSERT INTO route_files 
                (name, drone_id, file_path, file_content)
                VALUES 
                (%(name)s, %(drone_id)s, %(file_path)s, %(file_content)s)
                """
                cursor.execute(sql, file_data)
                file_id = cursor.lastrowid

            connection.commit()
            connection.close()

            return {
                'success': True,
                'data': {
                    'id': file_id
                }
            }
        except Exception as e:
            logger.error(f"创建航线文件失败: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'创建航线文件失败: {str(e)}'
            }

    @staticmethod
    def update_route_file(file_id: int, file_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新航线文件
        
        Args:
            file_id (int): 航线文件ID
            file_data (Dict[str, Any]): 航线文件数据
            
        Returns:
            Dict[str, Any]: 更新结果
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败，无法更新航线文件")
            return {
                'success': False,
                'message': '数据库连接失败，无法更新航线文件'
            }

        try:
            with connection.cursor() as cursor:
                update_fields = {k: v for k, v in file_data.items() if k != 'id'}
                if not update_fields:
                    connection.close()
                    return {
                        'success': False,
                        'message': '没有需要更新的字段'
                    }

                valid_fields = {k: v for k, v in update_fields.items() if k in [
                    'name', 'drone_id', 'file_path', 'file_content'
                ]}

                set_clause = ", ".join([f"{key} = %({key})s" for key in valid_fields.keys()])
                sql = f"UPDATE route_files SET {set_clause} WHERE id = %(id)s"
                update_fields['id'] = file_id

                cursor.execute(sql, update_fields)
            connection.close()

            return {
                'success': True,
                'message': '航线文件更新成功'
            }
        except Exception as e:
            logger.error(f"更新航线文件失败: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'更新航线文件失败: {str(e)}'
            }

    @staticmethod
    def delete_route_file(file_id: int) -> Dict[str, Any]:
        """
        删除航线文件
        
        Args:
            file_id (int): 航线文件ID
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败，无法删除航线文件")
            return {
                'success': False,
                'message': '数据库连接失败，无法删除航线文件'
            }

        try:
            with connection.cursor() as cursor:
                sql = "DELETE FROM route_files WHERE id = %s"
                cursor.execute(sql, (file_id,))
            connection.close()

            return {
                'success': True,
                'message': '航线文件删除成功'
            }
        except Exception as e:
            logger.error(f"删除航线文件失败: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'删除航线文件失败: {str(e)}'
            }

    @staticmethod
    def delete_route_files_batch(file_ids: List[int]) -> Dict[str, Any]:
        """
        批量删除航线文件
        
        Args:
            file_ids (List[int]): 航线文件ID列表
            
        Returns:
            Dict[str, Any]: 删除结果
        """
        connection = get_local_db_connection()
        if connection is None:
            logger.warning("数据库连接失败，无法批量删除航线文件")
            return {
                'success': False,
                'message': '数据库连接失败，无法批量删除航线文件'
            }

        try:
            if not file_ids:
                return {
                    'success': False,
                    'message': '未提供要删除的航线文件ID'
                }

            placeholders = ','.join(['%s'] * len(file_ids))
            sql = f"DELETE FROM route_files WHERE id IN ({placeholders})"

            with connection.cursor() as cursor:
                cursor.execute(sql, file_ids)
            connection.close()

            return {
                'success': True,
                'message': f'成功删除 {len(file_ids)} 个航线文件'
            }
        except Exception as e:
            logger.error(f"批量删除航线文件失败: {e}")
            if connection:
                connection.rollback()
                connection.close()
            return {
                'success': False,
                'message': f'批量删除航线文件失败: {str(e)}'
            }


# 全局航线仓库实例
route_repository = RouteRepository()