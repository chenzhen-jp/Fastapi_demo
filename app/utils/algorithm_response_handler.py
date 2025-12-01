# coding=utf-8
"""
算法响应处理器
订阅算法端的响应消息，并更新任务状态
"""
import json
import time
import threading
from typing import Dict, Any, Optional
import pymysql
from datetime import datetime

from vvdutils import XSubClient
from boeyeutils import get_param_dict, ModuleName
from .cpcs_protocol import CPCSProtocol


class AlgorithmResponseHandler:
    """
    算法响应处理器
    订阅算法端的响应消息，并更新任务状态
    """
    
    # 算法响应中的任务状态到数据库状态的映射
    STATUS_MAPPING = {
        0: '已完成',      # 成功完成
        1: '失败',        # 一般失败
        2: '进行中',      # 任务正在进行
        3: '已取消',      # 任务被取消
        # 可以根据需要添加更多状态映射
    }
    
    def __init__(self, db_config: Dict[str, Any], alg_info_conn=None, 
                 host: Optional[str] = None, port: Optional[str] = None):
        """
        初始化算法响应处理器
        
        Args:
            db_config: 数据库配置
            alg_info_conn: 算法信息连接参数
            host: ZMQ主机地址
            port: ZMQ端口
        """
        # 数据库配置
        self.db_config = db_config
        
        # ZMQ订阅客户端配置
        try:
            param_dict = {}
            if host is None or port is None and alg_info_conn is not None:
                module_param_dict = get_param_dict(alg_info_conn)
                param_dict = module_param_dict.get(ModuleName.Messenger, {})
                
            self.x_pub_port = str(port) if port is not None else param_dict.get('ZMQ_X_PUB_PORT', '8007')
            self.host = host if host is not None else param_dict.get('ZMQ_SERVER_IP', '47.109.97.43')
        except Exception as e:
            print(f"初始化ZMQ配置时出错: {e}")
            # 使用默认配置
            self.x_pub_port = str(port) if port is not None else '8007'
            self.host = host if host is not None else '47.109.97.43'
        
        print(f" @@ build algorithm response handler: host - {self.host} x_pub_port - {self.x_pub_port}. ")
        
        # 初始化ZMQ订阅客户端
        self.client = XSubClient(self.host, self.x_pub_port)
        
        # 控制订阅线程的标志
        self.running = False
        self.subscribe_thread = None
        
    def get_db_connection(self):
        """
        获取数据库连接
        
        Returns:
            数据库连接对象
        """
        try:
            connection = pymysql.connect(**self.db_config)
            return connection
        except Exception as e:
            print(f"数据库连接失败: {e}")
            return None
    
    def update_task_status(self, task_id: str, status_code: int, result_info: Dict[str, Any] = None):
        """
        更新任务状态
        
        Args:
            task_id: 任务ID
            status_code: 状态码
            result_info: 结果信息
        """
        # 根据状态码映射到数据库状态
        db_status = self.STATUS_MAPPING.get(status_code, '未知')
        
        connection = self.get_db_connection()
        if connection is None:
            print(f"无法连接到数据库，任务 {task_id} 状态更新失败")
            return False
            
        try:
            with connection.cursor() as cursor:
                # 更新任务状态
                sql = """
                UPDATE construction_tasks 
                SET status = %s, updated_at = %s
                WHERE id = %s
                """
                cursor.execute(sql, (db_status, datetime.now(), task_id))
                connection.commit()
                
                print(f"任务 {task_id} 状态已更新为: {db_status}")
                return True
        except Exception as e:
            print(f"更新任务 {task_id} 状态时出错: {e}")
            return False
        finally:
            connection.close()
    
    def handle_add_task_response(self, message: Dict[str, Any]):
        """
        处理添加任务的响应
        
        Args:
            message: 响应消息
        """
        try:
            content = message.get('content', {})
            
            # 从content中提取任务ID
            task_id = content.get('task_id', 'unknown')
            
            # 获取结果码
            result_code = message.get('result', 1)  # 默认为失败
            
            print(f"收到添加任务响应，任务ID: {task_id}, 结果码: {result_code}")
            
            # 更新任务状态
            self.update_task_status(task_id, result_code, content)
            
        except Exception as e:
            print(f"处理添加任务响应时出错: {e}")
    
    def handle_message(self, message_str: str):
        """
        处理接收到的消息
        
        Args:
            message_str: 消息字符串
        """
        try:
            # 解析消息
            if message_str.startswith("Software"):
                message_str = message_str[len("Software"):]
                
            message = json.loads(message_str)
            
            # 检查是否为响应消息
            msg_id = message.get('msg_id', '')
            
            # 处理添加任务的响应
            if msg_id == CPCSProtocol.ADD_TASK_ACK:
                self.handle_add_task_response(message)
            # 可以添加处理其他类型响应的逻辑
            # elif msg_id == CPCSProtocol.GET_ACTIVE_ALG_UNITS_ACK:
            #     self.handle_get_active_alg_units_response(message)
                
        except json.JSONDecodeError as e:
            print(f"解析消息JSON时出错: {e}")
        except Exception as e:
            print(f"处理消息时出错: {e}")
    
    def subscribe_messages(self):
        """
        订阅并处理消息
        """
        print("开始订阅算法端响应消息...")
        
        while self.running:
            try:
                # 接收消息
                message = self.client.sub()
                if message:
                    self.handle_message(message)
            except Exception as e:
                print(f"接收消息时出错: {e}")
                time.sleep(1)  # 出错时短暂休眠
    
    def start_subscribe(self):
        """
        启动订阅线程
        """
        if not self.running:
            self.running = True
            self.subscribe_thread = threading.Thread(target=self.subscribe_messages, daemon=True)
            self.subscribe_thread.start()
            print("算法响应订阅线程已启动")
        else:
            print("算法响应订阅线程已在运行中")
    
    def stop_subscribe(self):
        """
        停止订阅线程
        """
        self.running = False
        if self.subscribe_thread and self.subscribe_thread.is_alive():
            self.subscribe_thread.join(timeout=5)
        print("算法响应订阅线程已停止")


# 使用示例
if __name__ == "__main__":
    # 数据库配置
    db_config = {
        'host': '47.109.97.43',
        'port': 10302,
        'user': 'boeye',
        'password': 'bolight3',
        'database': 'CPCS_ALG_INFO',
        'charset': 'utf8mb4',
        'autocommit': True,
        'connect_timeout': 10,
        'read_timeout': 10,
        'write_timeout': 10
    }
    
    # 创建响应处理器
    response_handler = AlgorithmResponseHandler(db_config, host='47.109.97.43', port='8007')
    
    # 启动订阅
    response_handler.start_subscribe()
    
    try:
        # 保持程序运行
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("程序被中断")
    finally:
        # 停止订阅
        response_handler.stop_subscribe()