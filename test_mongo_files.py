# coding=utf-8
import logging
from app.utils.pymongodb_database import MongoConfig
from pymongo import MongoClient
import gridfs
from bson import ObjectId

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_mongo_files():
    """测试MongoDB中的文件"""
    try:
        # 创建MongoDB连接配置
        mongo_config = MongoConfig()
        logger.info(f"MongoDB配置: host={mongo_config.MONGO_HOST}, port={mongo_config.MONGO_PORT}, "
                    f"db={mongo_config.MONGO_DB_NAME}")
        
        # 创建MongoDB客户端连接
        client = MongoClient(
            host=mongo_config.MONGO_HOST,
            port=mongo_config.MONGO_PORT,
            username=mongo_config.MONGO_DB_USERNAME,
            password=mongo_config.MONGO_DB_PASSWORD,
            authSource=mongo_config.MONGO_DB_NAME,
            serverSelectionTimeoutMS=5000,  # 5秒超时
            connectTimeoutMS=5000
        )
        
        # 测试连接
        client.server_info()
        logger.info("MongoDB连接成功")
        
        # 获取GridFS数据库
        db = client[mongo_config.MONGO_DB_NAME]
        fs = gridfs.GridFS(db)
        
        # 使用固定ID查询特定文件
        # 这里使用一个示例ID，您可以替换为实际需要查询的ID
        test_id = "690c0f2dac62484b7b7f18bd"  # 您提到的ID
        logger.info(f"尝试通过ID查找文件: {test_id}")
        
        file = None
        try:
            # 首先尝试将ID作为ObjectId处理
            file = fs.get(ObjectId(test_id))
            logger.info(f"通过ObjectId找到文件: {test_id}")
        except Exception as e1:
            logger.info(f"通过ObjectId查找失败: {e1}")
            
            # 然后尝试将ID作为文件名处理
            try:
                file = fs.get_last_version(filename=test_id)
                logger.info(f"通过文件名找到文件: {test_id}")
            except Exception as e2:
                logger.info(f"通过文件名查找失败: {e2}")
                
                # 尝试几种可能的文件名变体
                possible_names = [
                    f"{test_id}.pdf",
                    f"report_{test_id}",
                    f"report_{test_id}.pdf"
                ]
                
                found = False
                for name in possible_names:
                    try:
                        file = fs.get_last_version(filename=name)
                        logger.info(f"通过可能的文件名找到文件: {name}")
                        found = True
                        break
                    except Exception as e:
                        logger.info(f"通过可能的文件名 {name} 查找失败: {e}")
                
                if not found:
                    logger.info(f"未找到ID为 {test_id} 的文件")
        
        # 如果找到了文件，尝试下载它
        if file:
            logger.info(f"找到文件，开始下载...")
            logger.info(f"   文件ID: {file._id}")
            logger.info(f"   文件名: {getattr(file, 'filename', 'None')}")
            logger.info(f"   上传时间: {file.uploadDate}")
            logger.info(f"   长度: {file.length} 字节")
            
            # 读取文件内容
            file_data = file.read()
            logger.info(f"文件内容大小: {len(file_data)} 字节")
            
            # 将文件保存到本地
            filename = getattr(file, 'filename', None) or f"downloaded_file_{file._id}"
            if not filename.endswith('.pdf'):
                filename += '.pdf'
                
            with open(filename, 'wb') as f:
                f.write(file_data)
            
            logger.info(f"文件已下载并保存为: {filename}")
        else:
            logger.info("未找到文件，无法下载")
            
    except Exception as e:
        logger.error(f"测试MongoDB文件时出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_mongo_files()