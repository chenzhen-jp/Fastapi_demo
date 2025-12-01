# coding=utf-8
# advanced_websocket_server.py
import asyncio
import websockets
import json
import time
import threading
from datetime import datetime
import math
import pymysql
import logging
from decimal import Decimal
import traceback
import sys
# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 存储连接的客户端和它们的订阅状态
# websocket -> {"subscribed_drones": set, "subscribed_reports": set, "last_heartbeat": float}
connected_clients = {}

# 数据库连接信息
DB_CONFIG = {
    "host": "47.109.97.43",
    "user": "boeye",
    "password": "bolight3",
    "port": 10302,
    "database": None,  # 将在运行时确定
    "charset": 'utf8mb4',
    "autocommit": True,
    "connect_timeout": 10,
    "read_timeout": 10,
    "write_timeout": 10
}

# 全局数据库连接和缓存
db_connection = None
drone_data_cache = {}  # 缓存无人机数据
cache_timestamp = 0
CACHE_TIMEOUT = 30  # 缓存30秒

# 控制数据更新的标志
updating_data = False
update_thread = None
# 存储事件循环引用
event_loop = None

# 存储无人机初始高度
drone_height_history = {}  # 用于存储每个无人机的初始高度

# 自定义JSON编码器，处理Decimal类型
class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super(DecimalEncoder, self).default(obj)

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

def connect_to_database():
    """建立数据库连接"""
    global db_connection
    try:
        db_connection = pymysql.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            port=DB_CONFIG["port"],
            charset=DB_CONFIG["charset"],
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True,
            connect_timeout=DB_CONFIG.get("connect_timeout", 10),
            read_timeout=DB_CONFIG.get("read_timeout", 10),
            write_timeout=DB_CONFIG.get("write_timeout", 10)
        )
        logger.info("✅ 成功连接到 MySQL 数据库")
        return True
    except Exception as e:
        logger.error(f"❌ 连接数据库失败: {e}")
        return False

def get_database_tables(connection):
    """获取指定数据库中的所有表"""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SHOW DATABASES")
            databases = [row['Database'] for row in cursor.fetchall()]
            logger.info(f"获取到数据库列表: {databases}")
            if databases:
                database_name = databases[1]  # 使用第二个数据库
                DB_CONFIG["database"] = database_name

                # 选择数据库
                cursor.execute(f"USE `{database_name}`")
                # 获取表列表
                cursor.execute("SHOW TABLES")
                tables = [list(row.values())[0] for row in cursor.fetchall()]

                logger.info(f"✅ 成功获取数据库 '{database_name}' 中的表列表: {tables}")
                return True, tables
            else:
                logger.warning("未找到任何数据库")
                return False, "未找到任何数据库"
    except pymysql.Error as e:
        error_code, error_message = e.args
        logger.error(f"❌ MySQL错误 - 代码: {error_code}, 消息: {error_message}")
        return False, f"MySQL错误 - 代码: {error_code}, 消息: {error_message}"
    except Exception as e:
        logger.error(f"❌ 获取数据库表列表失败: {e}")
        logger.error(f"错误类型: {type(e).__name__}")
        return False, str(e)

def get_drone_data(drone_id):
    """从数据库获取无人机数据"""
    global db_connection, drone_data_cache, cache_timestamp

    current_time = time.time()

    # 检查缓存是否过期
    if current_time - cache_timestamp > CACHE_TIMEOUT:
        # 缓存过期，需要重新获取表信息
        if db_connection is None:
            logger.warning("数据库连接为空，尝试重新连接")
            if not connect_to_database():
                logger.error("重新连接数据库失败")
                return None
        try:
            with db_connection.cursor() as cursor:
                sql = "SELECT * FROM CPCS_ALG_INFO.drone_state"
                cursor.execute(sql)
                rows = cursor.fetchall()
                drone_data_cache = convert_decimal_to_float(rows)
                logger.info(f"✅ 获取无人机数据缓存，共 {len(drone_data_cache)} 条记录")
                drone_data_cache = {}
                for row in rows:
                    drone_id_key = row.get('drone_id')
                    if drone_id_key:
                        drone_data_cache[drone_id_key] = row

                cache_timestamp = current_time
                logger.info(f"✅ 更新无人机数据缓存，共 {len(drone_data_cache)} 条记录")
        except Exception as e:
            logger.error(f"❌ 获取无人机数据失败: {e}")
        # 尝试重新连接数据库
            if not connect_to_database():
                logger.error("重新连接数据库失败")
            return None
            # 尝试重新连接数据库

    # 从缓存中获取数据
    return drone_data_cache.get(drone_id)

def get_drone_initial_height(drone_id):
    """获取无人机的初始海拔高度"""
    global drone_height_history, db_connection

    # 如果已经记录过该无人机的初始高度，直接返回
    if drone_id in drone_height_history:
        logger.debug(f"无人机 {drone_id} 初始高度已缓存: {drone_height_history[drone_id]}")
        return drone_height_history[drone_id]

    # 检查数据库连接
    if db_connection is None:
        logger.warning("数据库连接为空，尝试重新连接")
        if not connect_to_database():
            logger.error("重新连接数据库失败")
            return 0

    # 否则从数据库获取
    try :
        with db_connection.cursor() as cursor:
            cursor.execute(f"USE `{DB_CONFIG['database']}`")
            cursor.execute(f"SELECT drone_id, height FROM CPCS_ALG_INFO.airport_state WHERE drone_id = %s", (drone_id,))
            row = cursor.fetchone()
            if row and row.get('height') is not None:
                initial_height = float(row.get('height', 0))
                drone_height_history[drone_id] = initial_height
                logger.info(f"无人机 {drone_id} 获取初始高度成功: {initial_height}")
                return initial_height
            else:
                logger.warning(f"无人机 {drone_id} 在数据库中未找到初始高度信息")
                return 0
    except Exception as e:
        logger.error(f"❌ 获取无人机 {drone_id} 的初始高度失败: {e}")
        return 0

async def register_client(websocket):
    """注册新客户端"""
    connected_clients[websocket] = {
        "subscribed_drones": set(),
        "last_heartbeat": time.time()
    }
    logger.info(f"客户端已连接，当前连接数: {len(connected_clients)}")

async def unregister_client(websocket):
    """注销客户端"""
    if websocket in connected_clients:
        subscribed_drone_count = len(connected_clients[websocket]["subscribed_drones"])
        subscribed_report_count = len(connected_clients[websocket].get("subscribed_reports", set()))
        del connected_clients[websocket]
        logger.info(f"客户端已断开，之前订阅了 {subscribed_drone_count} 个无人机和 {subscribed_report_count} 个报告，当前连接数: {len(connected_clients)}")
    else:
        logger.info(f"客户端已断开，当前连接数: {len(connected_clients)}")

async def send_report_progress(request_id, progress):
    """向订阅了特定报告进度的客户端发送进度更新"""
    logger.debug(f"准备发送报告进度更新: 请求ID={request_id}, 进度={progress}%")
    
    # 断开的客户端列表
    disconnected = set()
    
    # 向所有订阅了此报告的客户端发送进度更新
    for client, info in connected_clients.items():
        try:
            # 检查客户端是否订阅了此报告的进度更新
            if "subscribed_reports" in info and request_id in info["subscribed_reports"]:
                # 发送进度更新消息
                message_data = {
                    "type": "report_progress",
                    "request_id": request_id,
                    "progress": progress
                }
                message = json.dumps(message_data)
                await client.send(message)
                logger.debug(f"已向客户端发送报告进度更新: 请求ID={request_id}, 进度={progress}%")
        except websockets.exceptions.ConnectionClosed:
            disconnected.add(client)
            logger.warning("客户端连接已关闭")
        except Exception as e:
            logger.error(f"发送报告进度更新到客户端时出错: {e}")
            disconnected.add(client)
    
    # 移除断开的客户端
    for client in disconnected:
        if client in connected_clients:
            del connected_clients[client]
    
    if disconnected:
        logger.info(f"已清理 {len(disconnected)} 个断开的客户端连接")

async def broadcast_data():
    """向所有订阅的客户端广播数据"""
    logger.debug(f"开始广播数据，当前有 {len(connected_clients)} 个客户端连接")

    if connected_clients:
        # 断开的客户端列表
        disconnected = set()

        # 收集所有需要获取数据的无人机ID
        all_requested_drones = set()
        for client_info in connected_clients.values():
            all_requested_drones.update(client_info["subscribed_drones"])

        logger.debug(f"需要获取数据的无人机ID: {all_requested_drones}")

        # 获取所有需要的无人机数据
        drone_data_dict = {}
        for drone_id in all_requested_drones:
            drone_data = get_drone_data(drone_id)
            if drone_data:
                drone_data_dict[drone_id] = drone_data
            else:
                logger.warning(f"未能获取到无人机 {drone_id} 的数据")

        logger.debug(f"成功获取 {len(drone_data_dict)} 个无人机的数据")

        # 向所有客户端发送数据
        for client, info in connected_clients.items():
            try:
                # 为每个订阅的无人机发送数据
                for drone_id in info["subscribed_drones"]:
                    if drone_id in drone_data_dict:
                        drone_data = drone_data_dict[drone_id]

                        # 获取无人机初始高度
                        initial_height = get_drone_initial_height(drone_id)
                        logger.debug(f"无人机 {drone_id} 初始高度: {initial_height}")
                        # 组装数据，增加None值处理
                        message_data = {
                            "timestamp": datetime.utcnow().isoformat() + "Z",
                            "drone_id": drone_id,
                            "longitude": float(drone_data.get('longitude', 0)) if drone_data.get('longitude') is not None else 0,
                            "latitude": float(drone_data.get('latitude', 0)) if drone_data.get('latitude') is not None else 0,
                            "height": float(drone_data.get('height', 0)) - initial_height if drone_data.get('height') is not None else 0,
                            "heading": float(drone_data.get('attitude_head', 0) - 90) if drone_data.get('attitude_head') is not None else 0,
                            "pitch": float(drone_data.get('attitude_pitch', 0)) if drone_data.get('attitude_pitch') is not None else 0,
                            "roll": float(drone_data.get('attitude_roll', 0)) if drone_data.get('attitude_roll') is not None else 0,
                            "battery": float(drone_data.get('capacity_percent', 0)) if drone_data.get('capacity_percent') is not None else 0

                        }

                        message = json.dumps(message_data, cls=DecimalEncoder)
                        await client.send(message)
                        logger.info(f"发送无人机 {drone_id} 数据到客户端: 经度={message_data['longitude']}, 纬度={message_data['latitude']}, 高度={message_data['height']},角度={message_data['heading']},俯仰={message_data['pitch']}, 翻滚={message_data['roll']}")
                    else:
                        # 发送错误信息
                        error_message = json.dumps({
                            "timestamp": datetime.utcnow().isoformat() + "Z",
                            "error": f"无法获取无人机 {drone_id} 数据",
                            "drone_id": drone_id
                        })
                        await client.send(error_message)
                        logger.warning(f"无法获取无人机 {drone_id} 数据，已发送错误信息")
            except websockets.exceptions.ConnectionClosed:
                disconnected.add(client)
                logger.warning("客户端连接已关闭")
            except Exception as e:
                logger.error(f"发送数据到客户端时出错: {e}")
                logger.error(f"错误堆栈: {traceback.format_exc()}")
                disconnected.add(client)

        # 移除断开的客户端
        for client in disconnected:
            if client in connected_clients:
                del connected_clients[client]

        logger.debug(f"数据广播完成，断开了 {len(disconnected)} 个客户端")

def update_device_data():
    """更新设备数据（在单独线程中运行）"""
    global updating_data
    while updating_data:
        try:
            # 广播数据给所有订阅的客户端
            if any(info["subscribed_drones"] for info in connected_clients.values()):
                logger.debug("有客户端订阅了无人机，准备广播数据")
                # 使用存储的事件循环
                if event_loop and not event_loop.is_closed():
                    asyncio.run_coroutine_threadsafe(broadcast_data(), event_loop)
                else:
                    logger.warning("事件循环已关闭，无法广播数据")
            else:
                logger.debug("没有客户端订阅无人机，跳过数据广播")
        except Exception as e:
            logger.error(f"更新设备数据时出错: {e}")
            logger.error(f"错误堆栈: {traceback.format_exc()}")

        time.sleep(1)  # 1秒更新一次

def start_data_update():
    """启动数据更新线程"""
    global updating_data, update_thread
    if not updating_data:
        updating_data = True
        update_thread = threading.Thread(target=update_device_data, daemon=True)
        update_thread.start()
        logger.info("✅ 数据更新线程已启动")
    else:
        logger.info("数据更新线程已在运行中")

def stop_data_update():
    """停止数据更新"""
    global updating_data
    updating_data = False
    logger.info("⏹️ 数据更新线程已停止")

async def handle_client_message(websocket, message):
    """处理客户端消息"""
    try:
        data = json.loads(message)
        message_type = data.get("type")
        logger.info(f"收到客户端消息，类型: {message_type}")

        if message_type == "subscribe":
            # 客户端订阅位置更新
            drone_ids = data.get("drone_ids")
            if drone_ids and isinstance(drone_ids, list):
                # 订阅多个无人机
                logger.info(f"客户端请求订阅 {len(drone_ids)} 个无人机: {drone_ids}")
                for drone_id in drone_ids:
                    if drone_id:
                        connected_clients[websocket]["subscribed_drones"].add(drone_id)
                        logger.info(f"客户端订阅无人机 {drone_id} 数据")
            else:
                # 订阅单个无人机
                drone_id = data.get("drone_id")
                if drone_id:
                    connected_clients[websocket]["subscribed_drones"].add(drone_id)
                    logger.info(f"客户端订阅无人机 {drone_id} 数据")
                else:
                    logger.warning("订阅请求缺少无人机ID")

            # 打印当前订阅状态
            total_subscribed = sum(len(info["subscribed_drones"]) for info in connected_clients.values())
            logger.info(f"订阅状态更新 - 当前总订阅数: {total_subscribed}, 客户端订阅数: {len(connected_clients[websocket]['subscribed_drones'])}")

            # 如果这是第一个订阅客户端，开始更新数据
            if updating_data == False and any(info["subscribed_drones"] for info in connected_clients.values()):
                logger.info("检测到首个订阅，启动数据更新线程")
                start_data_update()

        elif message_type == "unsubscribe":
            # 客户端取消订阅
            drone_ids = data.get("drone_ids")
            if drone_ids and isinstance(drone_ids, list):
                # 取消订阅多个无人机
                logger.info(f"客户端请求取消订阅 {len(drone_ids)} 个无人机: {drone_ids}")
                for drone_id in drone_ids:
                    if drone_id:
                        connected_clients[websocket]["subscribed_drones"].discard(drone_id)
                        # 如果这是该无人机的最后一个订阅者，可以从高度历史中移除
                        # 但为了效率，我们保留这些数据
                        logger.info(f"客户端取消订阅无人机 {drone_id} 数据")
            else:
                # 取消订阅单个无人机
                drone_id = data.get("drone_id")
                if drone_id:
                    connected_clients[websocket]["subscribed_drones"].discard(drone_id)
                    logger.info(f"客户端取消订阅无人机 {drone_id} 数据")
                else:
                    # 取消订阅所有无人机
                    count = len(connected_clients[websocket]["subscribed_drones"])
                    connected_clients[websocket]["subscribed_drones"].clear()
                    logger.info(f"客户端取消订阅所有无人机数据，共 {count} 个")

            # 打印当前订阅状态
            total_subscribed = sum(len(info["subscribed_drones"]) for info in connected_clients.values())
            logger.info(f"订阅状态更新 - 取消订阅后总订阅数: {total_subscribed}")

            # 如果没有客户端订阅了，停止更新数据
            if not any(info["subscribed_drones"] for info in connected_clients.values()):
                logger.info("没有客户端订阅无人机，停止数据更新线程")
                stop_data_update()

        elif message_type == "heartbeat":
            # 心跳消息，更新客户端最后活动时间
            connected_clients[websocket]["last_heartbeat"] = time.time()
            logger.debug("收到客户端心跳消息")

        elif message_type == "subscribe_report_progress":
            # 客户端订阅报告进度更新
            request_id = data.get("request_id")
            if request_id:
                # 将请求ID添加到客户端的订阅列表中
                if "subscribed_reports" not in connected_clients[websocket]:
                    connected_clients[websocket]["subscribed_reports"] = set()
                connected_clients[websocket]["subscribed_reports"].add(request_id)
                logger.info(f"客户端订阅报告进度更新，请求ID: {request_id}")
            else:
                logger.warning("订阅报告进度更新请求缺少request_id")
                
        elif message_type == "unsubscribe_report_progress":
            # 客户端取消订阅报告进度更新
            request_id = data.get("request_id")
            if request_id and "subscribed_reports" in connected_clients[websocket]:
                connected_clients[websocket]["subscribed_reports"].discard(request_id)
                logger.info(f"客户端取消订阅报告进度更新，请求ID: {request_id}")
            else:
                logger.warning("取消订阅报告进度更新请求缺少request_id或未订阅任何报告")

        else:
            logger.warning(f"未知消息类型: {message_type}")

    except json.JSONDecodeError:
        logger.error("接收到无效的JSON消息")
    except Exception as e:
        logger.error(f"处理客户端消息时出错: {str(e)}")
        logger.error(f"错误堆栈: {traceback.format_exc()}")
        logger.error(f"客户端对象: {websocket}")

# 根据websockets库的版本，使用适当的处理器签名
async def websocket_handler(websocket):
    """WebSocket连接处理器"""
    # 注册客户端
    await register_client(websocket)

    try:
        async for message in websocket:
            await handle_client_message(websocket, message)
    except websockets.exceptions.ConnectionClosed:
        logger.info("客户端连接已关闭")
    finally:
        # 注销客户端
        await unregister_client(websocket)

async def main():
    """主函数"""
    global event_loop, db_connection

    # 存储事件循环引用
    event_loop = asyncio.get_running_loop()

    # 建立数据库连接
    if not connect_to_database():
        logger.error("无法建立数据库连接，服务器将不会启动")
        return

    # 获取数据库表信息
    success, tables = get_database_tables(db_connection)
    if not success:
        logger.error("无法获取数据库表信息")
        return

    logger.info(f"数据库连接成功，可用表: {tables}")

    # 启动WebSocket服务器
    server = await websockets.serve(websocket_handler, "0.0.0.0", 9999)

    logger.info("WebSocket服务器启动在 ws://0.0.0.0:9999")
    logger.info("等待客户端连接...")

    try:
        # 保持服务器运行
        await server.wait_closed()
    finally:
        # 清理资源
        stop_data_update()
        if db_connection:
            db_connection.close()
            logger.info("数据库连接已关闭")


def run_in_thread():
    """在独立线程中运行WebSocket服务器"""
    import threading

    def server_thread():
        try:
            asyncio.run(main())
        except Exception as e:
            logger.error(f"WebSocket服务器在线程中运行出错: {e}")

    thread = threading.Thread(target=server_thread, daemon=True)
    thread.start()
    return thread
if __name__ == "__main__" and not sys.argv[0].endswith('run_all.py'):
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("服务器已停止")
    except Exception as e:
        logger.error(f"服务器运行出错: {e}")
        logger.error(f"错误堆栈: {traceback.format_exc()}")