# coding=utf-8
# init_database.py
"""
数据库初始化脚本
用于创建项目所需的数据库和表
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.models.database import get_local_db_connection
from app.utils.helpers import create_database_if_not_exists, create_task_table_if_not_exists


def init_database():
    """
    初始化数据库
    
    Returns:
        bool: 初始化是否成功
    """
    print("开始初始化数据库...")
    
    # 获取本地数据库连接（不指定数据库名）
    connection = get_local_db_connection()
    if connection is None:
        print("❌ 无法连接到本地数据库")
        return False
    
    try:
        # 创建数据库
        database_name = "CPCS_WEB_INFO"
        create_database_if_not_exists(connection, database_name)
        
        # 创建所有需要的表
        create_task_table_if_not_exists(connection, database_name)
        
        print("✅ 数据库初始化完成")
        return True
    except Exception as e:
        print(f"❌ 数据库初始化过程中出错: {e}")
        return False
    finally:
        if connection:
            connection.close()


if __name__ == "__main__":
    success = init_database()
    if success:
        print("数据库初始化成功！")
    else:
        print("数据库初始化失败！")
        sys.exit(1)