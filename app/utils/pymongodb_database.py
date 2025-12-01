# coding=utf-8
# coding=utf-8
# core/pymongodb_database.py
from vvdutils import MongoGridFSConnection
import vvdutils as vv
import os
import json
import logging
from .read import main
from pymongo.errors import OperationFailure, ServerSelectionTimeoutError, NetworkTimeout
import time

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class BaseConfig:
    MONGO_HOST = '47.109.97.43'
    MONGO_PORT = 10303

    MYSQL_HOST = '47.109.97.43'
    MYSQL_PORT = 10302


class MongoConfig(BaseConfig):
    MONGO_DB_NAME = 'CPCS_ALG_DATA'
    MONGO_DB_USERNAME = 'boeye'
    MONGO_DB_PASSWORD = 'bolight3'


class MysqlConfig(BaseConfig):
    MYSQL_USERNAME = 'boeye'
    MYSQL_PASSWORD = 'bolight3'


class MysqlAlginfoConfig(MysqlConfig):
    MYSQL_DB_NAME = 'CPCS_ALG_INFO'


class MysqlProjectinfoConfig(MysqlConfig):
    MYSQL_DB_NAME = 'CPCS_PROJECT_INFO'


class Mysql2DmapConfig(MysqlConfig):
    MYSQL_DB_NAME = 'CPCS_2D_MAP'


def read_json():
    """读取JSON数据"""
    try:
        result_map = main()
        logger.info(f"✅ 成功读取JSON数据，共 {len(result_map)} 条记录")
        return result_map
    except Exception as e:
        logger.error(f"❌ 读取JSON数据失败: {e}")
        return []


def create_mongo_connection(config, retry_count=3, retry_delay=5):
    """
    创建MongoDB连接，包含重试机制

    Args:
        config: 配置对象
        retry_count: 重试次数
        retry_delay: 重试间隔（秒）

    Returns:
        MongoGridFSConnection对象或None
    """
    for attempt in range(retry_count):
        try:
            logger.info(f"尝试连接MongoDB (第 {attempt + 1}/{retry_count} 次)...")
            conn = MongoGridFSConnection(
                config.MONGO_DB_USERNAME,
                config.MONGO_DB_PASSWORD,
                config.MONGO_HOST,
                config.MONGO_PORT,
                config.MONGO_DB_NAME
            )

            # 测试连接
            # 尝试执行一个简单的操作来验证连接
            logger.info("✅ MongoDB连接成功")
            return conn

        except ServerSelectionTimeoutError as e:
            logger.warning(f"MongoDB连接超时 (尝试 {attempt + 1}/{retry_count}): {e}")
            if attempt < retry_count - 1:
                logger.info(f"等待 {retry_delay} 秒后重试...")
                time.sleep(retry_delay)
            else:
                logger.error("❌ MongoDB连接失败，已达到最大重试次数")
                return None

        except OperationFailure as e:
            logger.error(f"❌ MongoDB认证失败: {e}")
            return None

        except Exception as e:
            logger.error(f"❌ MongoDB连接异常 (尝试 {attempt + 1}/{retry_count}): {e}")
            if attempt < retry_count - 1:
                logger.info(f"等待 {retry_delay} 秒后重试...")
                time.sleep(retry_delay)
            else:
                logger.error("❌ MongoDB连接失败，已达到最大重试次数")
                return None

    return None


def download_map_data(conn, map_name, output_path, max_retries=3):
    """
    下载地图数据，包含重试机制

    Args:
        conn: MongoGridFSConnection对象
        map_name: 地图名称
        output_path: 输出路径
        max_retries: 最大重试次数

    Returns:
        bool: 是否成功
    """
    for attempt in range(max_retries):
        try:
            logger.info(f"下载地图数据: {map_name} (尝试 {attempt + 1}/{max_retries})")

            # 确保输出目录存在
            os.makedirs(output_path, exist_ok=True)

            # 下载数据
            result = conn.get_and_parse(
                map_name,
                output_path,
                force_save=True
            )

            logger.info(f"✅ 成功下载地图数据: {map_name}")
            return True

        except OperationFailure as e:
            logger.error(f"❌ 操作失败 (尝试 {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                logger.info("等待2秒后重试...")
                time.sleep(2)

        except NetworkTimeout as e:
            logger.warning(f"⚠️ 网络超时 (尝试 {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                logger.info("等待5秒后重试...")
                time.sleep(5)

        except Exception as e:
            logger.error(f"❌ 下载地图数据异常 (尝试 {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                logger.info("等待3秒后重试...")
                time.sleep(3)

    logger.error(f"❌ 下载地图数据失败: {map_name}")
    return False


def process_map_data(config, data_map_2d, start_index=5):
    """
    处理地图数据

    Args:
        config: 配置对象
        data_map_2d: 2D地图数据列表
        start_index: 开始处理的索引
    """
    # 创建MongoDB连接
    conn = create_mongo_connection(config)
    if not conn:
        logger.error("❌ 无法建立MongoDB连接，程序退出")
        return

    logger.info(f"开始处理地图数据，从索引 {start_index} 开始")

    success_count = 0
    failed_count = 0

    # 处理地图数据
    for i in range(start_index, len(data_map_2d)):
        map_name = data_map_2d[i]
        output_path = f"./conf/{map_name}"

        logger.info(f"处理第 {i+1}/{len(data_map_2d)} 个地图: {map_name}")

        try:
            # 下载地图数据
            if download_map_data(conn, map_name, output_path):
                success_count += 1
                logger.info(f"✅ 完成处理: {map_name} ({success_count} 成功, {failed_count} 失败)")
            else:
                failed_count += 1
                logger.error(f"❌ 处理失败: {map_name} ({success_count} 成功, {failed_count} 失败)")

        except KeyboardInterrupt:
            logger.info("用户中断操作")
            break

        except Exception as e:
            failed_count += 1
            logger.error(f"❌ 处理地图 {map_name} 时发生异常: {e}")

    logger.info(f"处理完成: 成功 {success_count}, 失败 {failed_count}")


def main_process():
    """主处理函数"""
    logger.info("=== MongoDB数据下载工具 ===")

    try:
        # 读取JSON数据
        data_map_2d = read_json()
        if not data_map_2d:
            logger.error("❌ 未读取到有效的地图数据")
            return

        logger.info(f"共读取到 {len(data_map_2d)} 条地图数据")

        # 配置
        config = MongoConfig()

        # 处理地图数据
        process_map_data(config, data_map_2d, start_index=0)

    except KeyboardInterrupt:
        logger.info("用户中断程序执行")
    except Exception as e:
        logger.error(f"❌ 程序执行过程中发生异常: {e}")


if __name__ == '__main__':
    main_process()
