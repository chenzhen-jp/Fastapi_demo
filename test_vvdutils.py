# coding=utf-8
import logging
from app.utils.pymongodb_database import MongoConfig, create_mongo_connection

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_vvdutils():
    """测试vvdutils库的MongoDB连接"""
    try:
        # 创建MongoDB连接配置
        mongo_config = MongoConfig()
        logger.info(f"MongoDB配置: host={mongo_config.MONGO_HOST}, port={mongo_config.MONGO_PORT}, "
                    f"db={mongo_config.MONGO_DB_NAME}")
        
        # 创建MongoDB连接
        conn = create_mongo_connection(mongo_config)
        if not conn:
            logger.error("无法建立MongoDB连接")
            return
            
        logger.info("MongoDB连接成功")
        
        # 尝试获取数据数量
        try:
            data_num = conn.get_data_num()
            logger.info(f"数据库中的数据数量: {data_num}")
        except Exception as e:
            logger.error(f"获取数据数量失败: {e}")
            
        # 尝试通过一个假的ID获取数据，看返回什么
        try:
            fake_data = conn.get_by_id("6878b74da4995bcf8434e42d")
            logger.info(f"通过假ID获取数据成功: {type(fake_data)}")
        except Exception as e:
            logger.info(f"通过假ID获取数据失败（预期）: {e}")
            
    except Exception as e:
        logger.error(f"测试vvdutils时出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_vvdutils()