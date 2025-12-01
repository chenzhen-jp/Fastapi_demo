# coding=utf-8
# app/models/database.py (FastAPI版本)
import pymysql
import logging
from typing import Optional, Dict, Any

from app.config import Config

logger = logging.getLogger(__name__)


# 从配置中获取数据库配置
LOCAL_DB_CONFIG: Dict[str, Any] = {
    'host': Config.LOCAL_DB_HOST,
    'port': Config.LOCAL_DB_PORT,
    'user': Config.LOCAL_DB_USER,
    'password': Config.LOCAL_DB_PASSWORD,
    'database': Config.LOCAL_DB_NAME,
    'charset': 'utf8mb4',
    'autocommit': True,
    'connect_timeout': 2,  # 减少连接超时时间
    'read_timeout': 2,     # 减少读取超时时间
    'write_timeout': 2     # 减少写入超时时间
}

EXTERNAL_DB_CONFIG: Dict[str, Any] = {
    'host': Config.EXTERNAL_DB_HOST,
    'port': Config.EXTERNAL_DB_PORT,
    'user': Config.EXTERNAL_DB_USER,
    'password': Config.EXTERNAL_DB_PASSWORD,
    'database': Config.EXTERNAL_DB_NAME,
    'charset': 'utf8mb4',
    'autocommit': True,
    'connect_timeout': 5,
    'read_timeout': 5,
    'write_timeout': 5
}


def get_local_db_connection() -> Optional[pymysql.connections.Connection]:
    """获取本地数据库连接"""
    try:
        connection = pymysql.connect(**LOCAL_DB_CONFIG)
        logger.info("本地数据库连接成功")
        return connection
    except Exception as e:
        logger.error(f"本地数据库连接失败: {e}")
        return None


def get_external_db_connection() -> Optional[pymysql.connections.Connection]:
    """获取外部数据库连接"""
    try:
        connection = pymysql.connect(**EXTERNAL_DB_CONFIG)
        logger.info("外部数据库连接成功")
        return connection
    except Exception as e:
        logger.error(f"外部数据库连接失败: {e}")
        return None


def close_db_connection(connection: Optional[pymysql.connections.Connection]) -> None:
    """关闭数据库连接"""
    try:
        if connection and hasattr(connection, 'close'):
            connection.close()
            logger.info("数据库连接已关闭")
    except Exception as e:
        logger.error(f"关闭数据库连接时出错: {e}")


# 添加一个模拟连接函数用于测试环境
def get_mock_db_connection() -> Optional[pymysql.connections.Connection]:
    """获取模拟数据库连接（开发测试用）"""
    logger.info("使用模拟数据库连接")
    return None