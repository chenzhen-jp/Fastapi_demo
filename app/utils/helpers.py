# coding=utf-8
# app/utils/helpers.py
import os
import subprocess
import sys
import logging

logger = logging.getLogger(__name__)

# coding=utf-8
# core/pymysql_databases.py
import logging
import pymysql
import json
import logging
from datetime import datetime
from decimal import Decimal
import os
from app.models.database import get_local_db_connection, get_external_db_connection, close_db_connection

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def connect_to_mysql(host, user, password, port, database=None, charset='utf8mb4'):
    """
    连接到MySQL数据库

    Args:
        host (str): 数据库主机地址
        user (str): 用户名
        password (str): 密码
        port (int): 端口号
        database (str, optional): 数据库名称
        charset (str): 字符集

    Returns:
        tuple: (连接是否成功, 连接对象或错误信息)
    """
    try:
        connection = pymysql.connect(
            host=host,
            user=user,
            password=password,
            port=port,
            database=database,
            charset=charset,
            autocommit=True,
            connect_timeout=10,
            read_timeout=10,
            write_timeout=10
        )
        return True, connection
    except Exception as e:
        error_msg = f"连接MySQL数据库失败: {str(e)}"
        logger.error(error_msg)
        return False, error_msg


def get_databases_list(connection):
    """
    获取数据库列表

    Args:
        connection: MySQL连接对象

    Returns:
        tuple: (获取是否成功, 数据库列表或错误信息)
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute("SHOW DATABASES")
            databases = [row['Database'] if isinstance(row, dict) else row[0]
                         for row in cursor.fetchall()]
        return True, databases
    except Exception as e:
        error_msg = f"获取数据库列表失败: {str(e)}"
        logger.error(error_msg)
        return False, error_msg


def get_database_tables(connection, database_name=None):
    """
    获取指定数据库的表列表

    Args:
        connection: MySQL连接对象
        database_name (str, optional): 数据库名称

    Returns:
        tuple: (获取是否成功, 表列表或错误信息)
    """
    try:
        with connection.cursor() as cursor:
            if database_name:
                cursor.execute(f"USE `{database_name}`")

            cursor.execute("SHOW TABLES")
            tables = [row[f'Tables_in_{database_name}' if database_name else 'Tables_in_test']
                      if isinstance(row, dict) else row[0]
                      for row in cursor.fetchall()]
        return True, tables
    except Exception as e:
        error_msg = f"获取表列表失败: {str(e)}"
        logger.error(error_msg)
        return False, error_msg


def get_table_structure(connection, database_name, table_name):
    """
    获取指定表的结构信息

    Args:
        connection: MySQL连接对象
        database_name (str): 数据库名称
        table_name (str): 表名称

    Returns:
        tuple: (获取成功与否, 表结构信息或错误信息)
    """
    try:
        with connection.cursor() as cursor:
            # 先选择数据库
            cursor.execute(f"USE `{database_name}`")
            # 获取表结构
            cursor.execute(f"DESCRIBE `{table_name}`")
            structure = cursor.fetchall()
        logger.info(f"✅ 成功获取表 '{database_name}.{table_name}' 的结构信息")
        return True, structure
    except Exception as e:
        logger.error(f"❌ 获取表 '{database_name}.{table_name}' 的结构信息失败: {e}")
        return False, str(e)


def get_table_data(connection, database_name, table_name):
    """
    获取指定表的所有数据

    Args:
        connection: MySQL连接对象
        database_name (str): 数据库名称
        table_name (str): 表名称

    Returns:
        tuple: (获取成功与否, 表数据或错误信息)
    """
    try:
        with connection.cursor() as cursor:
            # 先选择数据库
            cursor.execute(f"USE `{database_name}`")
            # 获取表数据（无限制）
            cursor.execute(f"SELECT * FROM `{table_name}`")
            data = cursor.fetchall()
        logger.info(f"✅ 成功获取表 '{database_name}.{table_name}' 的全部数据，共 {len(data)} 行")
        return True, data
    except Exception as e:
        logger.error(f"❌ 获取表 '{database_name}.{table_name}' 的数据失败: {e}")
        return False, str(e)


def convert_decimal_to_float(obj):
    """
    递归转换对象中的Decimal类型为float类型

    Args:
        obj: 需要转换的对象

    Returns:
        转换后的对象
    """
    if isinstance(obj, dict):
        return {key: convert_decimal_to_float(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_decimal_to_float(item) for item in obj]
    elif isinstance(obj, Decimal):
        return float(obj)
    else:
        return obj


def save_data_to_json(data_2d, data_3d, paire_data, filename_prefix="model_data"):
    """
    将2D和3D数据保存到JSON文件

    Args:
        data_2d (list): 2D模型数据列表
        data_3d (list): 3D模型数据列表
        paire_data (list): 配对数据列表
        filename_prefix (str): 文件名前缀

    Returns:
        str: 保存的文件路径
    """
    try:
        # 转换Decimal类型为float类型
        data_2d_converted = convert_decimal_to_float(data_2d)
        data_3d_converted = convert_decimal_to_float(data_3d)
        paire_data_converted = convert_decimal_to_float(paire_data)

        # 创建数据字典
        data_dict = {
            "timestamp": datetime.now().isoformat(),
            "model_2d": data_2d_converted,
            "model_3d": data_3d_converted,
            "model_paire": paire_data_converted,
            "count": {
                "model_2d_count": len(data_2d_converted),
                "model_3d_count": len(data_3d_converted)
            }
        }

        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{filename_prefix}_{timestamp}.json"

        # 保存到文件，使用自定义编码器
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data_dict, f, ensure_ascii=False, indent=2)

        logger.info(f"✅ 数据已保存到文件: {filename}")
        return filename
    except Exception as e:
        logger.error(f"❌ 保存数据到JSON文件失败: {e}")
        return None


def save_data_to_separate_json(data_2d, data_3d, output_dir="output"):
    """
    将2D和3D数据分别保存到不同的JSON文件

    Args:
        data_2d (list): 2D模型数据列表
        data_3d (list): 3D模型数据列表
        output_dir (str): 输出目录

    Returns:
        tuple: (2D文件路径, 3D文件路径)
    """
    try:
        # 转换Decimal类型为float类型
        data_2d_converted = convert_decimal_to_float(data_2d)
        data_3d_converted = convert_decimal_to_float(data_3d)

        # 创建输出目录
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        # 生成时间戳
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # 保存2D数据
        data_2d_dict = {
            "timestamp": datetime.now().isoformat(),
            "models": data_2d_converted,
            "count": len(data_2d_converted)
        }
        file_2d = os.path.join(output_dir, f"model_2d_{timestamp}.json")
        with open(file_2d, 'w', encoding='utf-8') as f:
            json.dump(data_2d_dict, f, ensure_ascii=False, indent=2)

        # 保存3D数据
        data_3d_dict = {
            "timestamp": datetime.now().isoformat(),
            "models": data_3d_converted,
            "count": len(data_3d_converted)
        }
        file_3d = os.path.join(output_dir, f"model_3d_{timestamp}.json")
        with open(file_3d, 'w', encoding='utf-8') as f:
            json.dump(data_3d_dict, f, ensure_ascii=False, indent=2)

        logger.info(f"✅ 2D数据已保存到文件: {file_2d}")
        logger.info(f"✅ 3D数据已保存到文件: {file_3d}")
        return file_2d, file_3d
    except Exception as e:
        logger.error(f"❌ 保存数据到分离的JSON文件失败: {e}")
        return None, None


def save_paired_data_to_json(paired_data, filename="paired_model_data.json"):
    """
    将配对的2D和3D数据保存到JSON文件（增强版）

    Args:
        paired_data (list): 配对的数据列表，每个元素是一个包含model_2d和model_3d的字典
        filename (str): 文件名

    Returns:
        str: 保存的文件路径
    """
    try:
        # 转换Decimal类型为float类型
        paired_data_converted = convert_decimal_to_float(paired_data)

        # 创建数据字典
        data_dict = {
            "timestamp": datetime.now().isoformat(),
            "paired_models": paired_data_converted,
            "count": len(paired_data_converted)
        }

        # 生成带时间戳的文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if not filename.endswith('.json'):
            filename = f"{filename}.json"

        # 使用临时文件方式确保完整性
        temp_filename = filename + ".tmp"

        # 先写入临时文件
        with open(temp_filename, 'w', encoding='utf-8') as f:
            json.dump(data_dict, f, ensure_ascii=False, indent=2)

        # 确认写入成功后重命名为正式文件
        os.replace(temp_filename, filename)

        logger.info(f"✅ 配对数据已保存到文件: {filename}")
        logger.info(f"   数据条目数量: {len(paired_data_converted)}")

        # 验证文件是否完整
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                loaded_data = json.load(f)
                logger.info(f"✅ 文件验证成功，加载了 {len(loaded_data.get('paired_models', []))} 条记录")
        except Exception as verify_error:
            logger.error(f"❌ 文件验证失败: {verify_error}")

        return filename
    except Exception as e:
        logger.error(f"❌ 保存配对数据到JSON文件失败: {e}")
        # 清理临时文件
        if 'temp_filename' in locals() and os.path.exists(temp_filename):
            try:
                os.remove(temp_filename)
            except:
                pass
        return None


def close_connection(connection):
    """
    关闭MySQL连接

    Args:
        connection: MySQL连接对象
    """
    close_db_connection(connection)


def get_json_main_test():
    paired_models = []
    connection = get_external_db_connection()
    if connection is None:

        return paired_models

    else:
        try:
            with connection.cursor() as cursor:
                sql = """
                    SELECT drone_id,latitude,longitude,height FROM CPCS_ALG_INFO.drone_state;
                """
                cursor.execute(sql)
                result = cursor.fetchall()
                sql_task_sql = """
                    SELECT drone_id,task_id,route_data,drone_status  FROM CPCS_ALG_INFO.alg_task_info where drone_status=1;
                """
                cursor.execute(sql_task_sql)
                result_task = cursor.fetchall()
                print("查询任务结果:", result_task)
                
                for row in result:
                    drone_id, latitude, longitude, height = row

                    for drone_id_task, task_id, route_data, drone_status in result_task:

                        if drone_id == drone_id_task:
                            paired_models.append({
                                "model_2d": task_id,
                                "model_3d": route_data,
                                "drone_status": drone_status,
                                "drone_id": drone_id,
                                "drone_latitude": latitude,
                                "drone_longitude": longitude,
                                "drone_height": height,
                                "timestamp": datetime.now().isoformat()
                            })

                
                # 保存配对数据到JSON文件
                if paired_models:
                    filename = save_paired_data_to_json(paired_models, "paired_model_data")
                    if filename:
                        print(f"配对数据已保存到: {filename}")
                    else:
                        print("保存配对数据到文件失败")
                else:
                    print("没有配对数据需要保存")
                    
                return paired_models
                
        except Exception as e:
            print(f"查询数据库时发生错误: {e}")
            import traceback
            traceback.print_exc()
            return paired_models
        finally:
            close_db_connection(connection)


def create_database_if_not_exists(connection, database_name):
    """
    创建数据库（如果不存在）

    Args:
        connection: MySQL连接对象
        database_name (str): 数据库名称
    """
    try:
        with connection.cursor() as cursor:
            # 检查数据库是否存在
            cursor.execute("""
                SELECT SCHEMA_NAME 
                FROM information_schema.SCHEMATA 
                WHERE SCHEMA_NAME = %s
            """, (database_name,))

            result = cursor.fetchone()

            # 如果数据库不存在，则创建它
            if not result:
                cursor.execute(f"CREATE DATABASE `{database_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
                print(f"✅ 数据库 {database_name} 创建成功")
            else:
                print(f"ℹ️  数据库 {database_name} 已存在")

    except Exception as e:
        print(f"❌ 创建数据库时出错: {e}")
        # 不抛出异常，继续执行
        pass


def create_task_table_if_not_exists(connection, database_name):
    """
    创建任务表和计划表（如果不存在）

    Args:
        connection: MySQL连接对象
        database_name (str): 数据库名称
    """
    try:
        with connection.cursor() as cursor:
            # 先选择数据库
            cursor.execute(f"USE `{database_name}`")

            # 检查construction_plans表是否存在
            cursor.execute("""
                SELECT TABLE_NAME 
                FROM information_schema.TABLES 
                WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'construction_plans'
            """, (database_name,))

            if not cursor.fetchone():
                # 创建计划表
                create_plan_table_sql = """
                CREATE TABLE construction_plans (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    plan_name VARCHAR(255) NOT NULL,
                    plan_type VARCHAR(100) NOT NULL,
                    area_name VARCHAR(100) NOT NULL,
                    execution_device VARCHAR(255) NOT NULL,
                    pc_mac VARCHAR(255) DEFAULT '',
                    project_id VARCHAR(255) DEFAULT '',
                    project_name VARCHAR(255) DEFAULT '',
                    start_time DATETIME NOT NULL,
                    end_time DATETIME NOT NULL,
                    statistic_period VARCHAR(50),
                    polygon_coordinates JSON,
                    task_types JSON,
                    remark TEXT,
                    status VARCHAR(50) DEFAULT '未开始',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                cursor.execute(create_plan_table_sql)
                print("✅ 成功创建construction_plans表")
            else:
                print("ℹ️  construction_plans表已存在")

                # 检查并添加pc_mac字段（如果不存在）
                try:
                    cursor.execute("DESCRIBE construction_plans")
                    columns = [row['Field'] if isinstance(row, dict) else row[0] for row in cursor.fetchall()]
                    if 'pc_mac' not in columns:
                        cursor.execute("ALTER TABLE construction_plans ADD COLUMN pc_mac VARCHAR(255) DEFAULT ''")
                        print("✅ 成功为construction_plans表添加pc_mac字段")

                    # 检查并添加project_id字段（如果不存在）
                    if 'project_id' not in columns:
                        cursor.execute("ALTER TABLE construction_plans ADD COLUMN project_id VARCHAR(255) DEFAULT ''")
                        print("✅ 成功为construction_plans表添加project_id字段")

                    # 检查并添加project_name字段（如果不存在）
                    if 'project_name' not in columns:
                        cursor.execute("ALTER TABLE construction_plans ADD COLUMN project_name VARCHAR(255) DEFAULT ''")
                        print("✅ 成功为construction_plans表添加project_name字段")
                except Exception as e:
                    print(f"⚠️  检查或添加construction_plans表pc_mac、project_id或project_name字段时出错: {e}")

            # 检查construction_tasks表是否存在
            cursor.execute("""
                SELECT TABLE_NAME 
                FROM information_schema.TABLES 
                WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'construction_tasks'
            """, (database_name,))

            if not cursor.fetchone():
                # 创建任务表（不包含外键约束）
                create_task_table_sql = """
                CREATE TABLE construction_tasks (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    plan_id INT NOT NULL,
                    task_id VARCHAR(255) NOT NULL DEFAULT '',
                    task_name VARCHAR(255) NOT NULL,
                    plan_type VARCHAR(100) NOT NULL,
                    area_name VARCHAR(100) NOT NULL,
                    execution_device VARCHAR(255) NOT NULL,
                    pc_mac VARCHAR(255) DEFAULT '',
                    project_id VARCHAR(255) DEFAULT '',
                    project_name VARCHAR(255) DEFAULT '',
                    start_time DATETIME NOT NULL,
                    end_time DATETIME NOT NULL,
                    polygon_coordinates JSON,
                    task_types JSON,
                    remarks TEXT,
                    status VARCHAR(50) DEFAULT '未开始',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    INDEX idx_plan_id (plan_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                cursor.execute(create_task_table_sql)
                print("✅ 成功创建construction_tasks表")
            else:
                print("ℹ️  construction_tasks表已存在")

                # 检查并添加缺失的字段
                try:
                    cursor.execute("DESCRIBE construction_tasks")
                    columns = [row['Field'] if isinstance(row, dict) else row[0] for row in cursor.fetchall()]
                    
                    # 检查并添加plan_type字段（如果不存在）
                    if 'plan_type' not in columns:
                        cursor.execute("ALTER TABLE construction_tasks ADD COLUMN plan_type VARCHAR(100) NOT NULL")
                        print("✅ 成功为construction_tasks表添加plan_type字段")
                    
                    # 检查并添加area_name字段（如果不存在）
                    if 'area_name' not in columns:
                        cursor.execute("ALTER TABLE construction_tasks ADD COLUMN area_name VARCHAR(100) NOT NULL")
                        print("✅ 成功为construction_tasks表添加area_name字段")
                    
                    # 检查并添加pc_mac字段（如果不存在）
                    if 'pc_mac' not in columns:
                        cursor.execute("ALTER TABLE construction_tasks ADD COLUMN pc_mac VARCHAR(255) DEFAULT ''")
                        print("✅ 成功为construction_tasks表添加pc_mac字段")

                    # 检查并添加project_id字段（如果不存在）
                    if 'project_id' not in columns:
                        cursor.execute("ALTER TABLE construction_tasks ADD COLUMN project_id VARCHAR(255) DEFAULT ''")
                        print("✅ 成功为construction_tasks表添加project_id字段")
                        
                    # 检查并添加project_name字段（如果不存在）
                    if 'project_name' not in columns:
                        cursor.execute("ALTER TABLE construction_tasks ADD COLUMN project_name VARCHAR(255) DEFAULT ''")
                        print("✅ 成功为construction_tasks表添加project_name字段")

                    # 检查并添加task_id字段（如果不存在）
                    if 'task_id' not in columns:
                        cursor.execute("ALTER TABLE construction_tasks ADD COLUMN task_id VARCHAR(255) NOT NULL DEFAULT ''")
                        print("✅ 成功为construction_tasks表添加task_id字段")
                    else:
                        # 检查task_id字段长度，如果不够则修改
                        cursor.execute(
                            "SELECT CHARACTER_MAXIMUM_LENGTH FROM information_schema.COLUMNS WHERE TABLE_NAME = 'construction_tasks' AND COLUMN_NAME = 'task_id'")
                        result = cursor.fetchone()
                        if result and result[0] < 255:
                            cursor.execute("ALTER TABLE construction_tasks MODIFY COLUMN task_id VARCHAR(255) NOT NULL DEFAULT ''")
                            print("✅ 成功修改construction_tasks表task_id字段长度为255")
                            
                    # 检查并添加remarks字段（如果不存在）
                    if 'remarks' not in columns and 'remark' not in columns:
                        cursor.execute("ALTER TABLE construction_tasks ADD COLUMN remarks TEXT")
                        print("✅ 成功为construction_tasks表添加remarks字段")
                    elif 'remark' in columns and 'remarks' not in columns:
                        # 如果存在旧的remark字段，重命名为remarks
                        print("ℹ️  检测到旧的remark字段，将其重命名为remarks")
                        cursor.execute("ALTER TABLE construction_tasks CHANGE remark remarks TEXT")
                        print("✅ 成功将construction_tasks表的remark字段重命名为remarks字段")

                except Exception as e:
                    print(f"⚠️  检查或添加construction_tasks表字段时出错: {e}")

                # 检查索引
                try:
                    cursor.execute("""
                        SHOW INDEX FROM construction_tasks 
                        WHERE Key_name = 'idx_plan_id'
                    """)
                    if not cursor.fetchone():
                        cursor.execute("CREATE INDEX idx_plan_id ON construction_tasks (plan_id)")
                        print("✅ 成功为construction_tasks表添加idx_plan_id索引")
                except Exception as e:
                    print(f"⚠️  检查或添加construction_tasks表索引时出错: {e}")

            # 检查airport_info表是否存在
            cursor.execute("""
                SELECT TABLE_NAME 
                FROM information_schema.TABLES 
                WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'airport_info'
            """, (database_name,))

            if not cursor.fetchone():
                # 创建airport_info表
                create_airport_info_table_sql = """
                CREATE TABLE airport_info (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    airport_id VARCHAR(255) NOT NULL UNIQUE,
                    pc_mac VARCHAR(255),
                    model VARCHAR(255) NOT NULL,
                    drone_id VARCHAR(255) NOT NULL,
                    `desc` TEXT,
                    project_id INT DEFAULT 0,
                    `map` VARCHAR(255),
                    yukong_user VARCHAR(255),
                    yukong_password VARCHAR(255),
                    yukong_clientid VARCHAR(255),
                    yukong_url VARCHAR(255),
                    yukong_port INT DEFAULT 1883,
                    minio_user VARCHAR(255),
                    minio_password VARCHAR(255),
                    minio_url VARCHAR(255),
                    minio_port INT DEFAULT 9000,
                    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_airport_id (airport_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                cursor.execute(create_airport_info_table_sql)
                print("✅ 成功创建airport_info表")

            # 检查airport_state表是否存在
            cursor.execute("""
                SELECT TABLE_NAME 
                FROM information_schema.TABLES 
                WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'airport_state'
            """, (database_name,))

            if not cursor.fetchone():
                # 创建airport_state表
                create_airport_state_table_sql = """
                CREATE TABLE airport_state (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    airport_id VARCHAR(255) NOT NULL UNIQUE,
                    status TINYINT DEFAULT 1,
                    last_update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    INDEX idx_airport_id (airport_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                cursor.execute(create_airport_state_table_sql)
                print("✅ 成功创建airport_state表")

            # 检查pc_info表是否存在
            cursor.execute("""
                SELECT TABLE_NAME 
                FROM information_schema.TABLES 
                WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'pc_info'
            """, (database_name,))

            if not cursor.fetchone():
                # 创建pc_info表
                create_pc_info_table_sql = """
                CREATE TABLE pc_info (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    mac VARCHAR(255) NOT NULL UNIQUE,
                    IP VARCHAR(255),
                    station_mode VARCHAR(255),
                    project_id VARCHAR(255),
                    map VARCHAR(255),
                    `desc` TEXT,
                    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_mac (mac)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                cursor.execute(create_pc_info_table_sql)
                print("✅ 成功创建pc_info表")

            # 检查drone_info表是否存在
            cursor.execute("""
                SELECT TABLE_NAME 
                FROM information_schema.TABLES 
                WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'drone_info'
            """, (database_name,))

            if not cursor.fetchone():
                # 创建drone_info表
                create_drone_info_table_sql = """
                CREATE TABLE drone_info (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    drone_id VARCHAR(255) NOT NULL UNIQUE,
                    camera_id VARCHAR(255),
                    model VARCHAR(255),
                    image_type VARCHAR(255),
                    radius VARCHAR(255),
                    task_height_offset VARCHAR(255),
                    `desc` TEXT,
                    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_drone_id (drone_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                cursor.execute(create_drone_info_table_sql)
                print("✅ 成功创建drone_info表")

            # 检查project_data表是否存在
            cursor.execute("""
                SELECT TABLE_NAME 
                FROM information_schema.TABLES 
                WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'project_data'
            """, (database_name,))

            if not cursor.fetchone():
                # 创建project_data表
                create_project_data_table_sql = """
                CREATE TABLE project_data (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    project_name VARCHAR(255) NOT NULL UNIQUE,
                    project_id VARCHAR(255) NOT NULL,
                    map_name VARCHAR(255),
                    description TEXT,
                    longitude DECIMAL(10, 6),
                    latitude DECIMAL(10, 6),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    INDEX idx_project_id (project_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                cursor.execute(create_project_data_table_sql)
                print("✅ 成功创建project_data表")
            else:
                # 检查并添加longitude和latitude字段（如果不存在）
                try:
                    cursor.execute("DESCRIBE project_data")
                    columns = [row['Field'] if isinstance(row, dict) else row[0] for row in cursor.fetchall()]
                    if 'longitude' not in columns:
                        cursor.execute("ALTER TABLE project_data ADD COLUMN longitude DECIMAL(10, 6)")
                        print("✅ 成功为project_data表添加longitude字段")
                    if 'latitude' not in columns:
                        cursor.execute("ALTER TABLE project_data ADD COLUMN latitude DECIMAL(10, 6)")
                        print("✅ 成功为project_data表添加latitude字段")
                except Exception as e:
                    print(f"⚠️  检查或添加project_data表longitude/latitude字段时出错: {e}")

            # 检查device_info表是否存在
            cursor.execute("""
                SELECT TABLE_NAME 
                FROM information_schema.TABLES 
                WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'device_info'
            """, (database_name,))

            if not cursor.fetchone():
                # 创建device_info表
                create_device_info_table_sql = """
                CREATE TABLE device_info (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    airport_id VARCHAR(255) NOT NULL,
                    pc_mac VARCHAR(255) NOT NULL,
                    drone_id VARCHAR(255) NOT NULL,
                    project_id VARCHAR(255),
                    project_name VARCHAR(255),
                    `desc` TEXT,
                    server_ip VARCHAR(255),
                    server_port INT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    INDEX idx_airport_id (airport_id),
                    INDEX idx_project_id (project_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                cursor.execute(create_device_info_table_sql)
                print("✅ 成功创建device_info表")
            else:
                # 检查并添加project_name字段（如果不存在）
                try:
                    cursor.execute("DESCRIBE device_info")
                    columns = [row['Field'] if isinstance(row, dict) else row[0] for row in cursor.fetchall()]
                    if 'project_name' not in columns:
                        cursor.execute("ALTER TABLE device_info ADD COLUMN project_name VARCHAR(255)")
                        print("✅ 成功为device_info表添加project_name字段")
                except Exception as e:
                    print(f"⚠️  检查或添加device_info表project_name字段时出错: {e}")

            # 提交事务
            connection.commit()
    except Exception as e:
        print(f"❌ 创建或更新表结构时出错: {e}")
        # 不抛出异常，继续执行
        pass


def save_task_to_database(connection, database_name, task_data):
    """
    将任务保存到数据库

    Args:
        connection: MySQL连接对象
        database_name (str): 数据库名称
        task_data (dict): 任务数据

    Returns:
        tuple: (保存成功与否, 插入的ID或错误信息)
    """
    try:
        with connection.cursor() as cursor:
            # 先选择数据库
            cursor.execute(f"USE `{database_name}`")

            # 插入任务数据的SQL语句
            insert_sql = """
            INSERT INTO construction_tasks (
                plan_name, plan_type, area_name, execution_device, 
                start_time, end_time, statistic_period, polygon_coordinates,
                task_types, remark, status
            ) VALUES (
                %(plan_name)s, %(plan_type)s, %(area_name)s, %(execution_device)s,
                %(start_time)s, %(end_time)s, %(statistic_period)s, %(polygon_coordinates)s,
                %(task_types)s, %(remark)s, %(status)s
            )
            """

            cursor.execute(insert_sql, task_data)
            connection.commit()
            inserted_id = cursor.lastrowid

        logger.info(f"✅ 任务保存成功，ID: {inserted_id}")
        return True, inserted_id
    except Exception as e:
        logger.error(f"❌ 保存任务失败: {e}")
        return False, str(e)


def get_all_tasks_from_database(connection, database_name):
    """
    从数据库获取所有任务

    Args:
        connection: MySQL连接对象
        database_name (str): 数据库名称

    Returns:
        tuple: (获取成功与否, 任务列表或错误信息)
    """
    try:
        with connection.cursor() as cursor:
            # 先选择数据库
            cursor.execute(f"USE `{database_name}`")

            # 查询所有任务的SQL语句
            select_sql = """
            SELECT 
                id, plan_name, plan_type, area_name, execution_device,
                start_time, end_time, statistic_period, polygon_coordinates,
                task_types, remark, status, created_at, updated_at
            FROM construction_tasks
            ORDER BY created_at DESC
            """

            cursor.execute(select_sql)
            tasks = cursor.fetchall()

        logger.info(f"✅ 成功获取 {len(tasks)} 个任务")
        # 确保返回的是列表格式
        if isinstance(tasks, tuple):
            tasks = list(tasks)
        return True, tasks
    except Exception as e:
        logger.error(f"❌ 获取任务失败: {e}")
        return False, str(e)


# 使用示例
if __name__ == "__main__":
    # 示例用法
    # result_2d, result_3d = get_json_main()
    # print(f"2d:{result_2d}")
    # print(f"3d:{result_3d}")
    get_json_main_test()