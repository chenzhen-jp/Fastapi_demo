# coding=utf-8
"""
博 eye 算法发布客户端测试类
"""
import json
import time
from typing import Dict, Any, Optional, Union, List

from vvdutils import XPubClient
from boeyeutils import get_param_dict, ModuleName
from .cpcs_protocol import CPCSProtocol


class BoeyeAlgPubClientTest:
    """
    博 eye 算法发布客户端测试类
    """
    AlgPubFilter = "Software"

    def __init__(self, alg_info_conn=None, host: Optional[str] = None, port: Optional[str] = None):
        """
        初始化客户端
        
        Args:
            alg_info_conn: 算法信息连接参数
            host: 主机地址
            port: 端口号
        """
        try:
            param_dict = {}
            if host is None or port is None:
                module_param_dict = get_param_dict(alg_info_conn)
                param_dict = module_param_dict.get(ModuleName.Messenger, {})

            self.x_sub_port = str(port) if port is not None else param_dict.get('ZMQ_X_SUB_PORT', '8006')
            self.host = host if host is not None else param_dict.get('ZMQ_SERVER_IP', '47.109.97.43')
        except Exception as e:
            print(f"初始化ZMQ配置时出错: {e}")
            # 使用默认配置
            self.x_sub_port = str(port) if port is not None else '8006'
            self.host = host if host is not None else '47.109.97.43'

        print(f" @@ build boeye pub client: host - {self.host} x_sub_port - {self.x_sub_port}. ")
        self.client = XPubClient(self.host, self.x_sub_port)
        time.sleep(2)

    def pub(self, msg_str: Union[Dict, str]) -> Any:
        """
        发布消息
        
        Args:
            msg_str: 消息字符串或字典
            
        Returns:
            发布结果
        """
        if isinstance(msg_str, dict):
            msg_str = json.dumps(msg_str, ensure_ascii=False)

        msg_str = str(msg_str)
        filtered_str = self.AlgPubFilter + msg_str

        return self.client.pub(filtered_str)

    def stop_task(self, task_id: str) -> None:
        """
        停止飞行任务
        
        Args:
            task_id: 任务ID
        """
        content = {'task_id': task_id}
        msg_id = "Boeye/CPCS/StopTask"
        
        # 使用新协议构造消息
        com_dict = CPCSProtocol.create_request(msg_id, content)
        self.pub(com_dict)
        
    def hello(self) -> None:
        """
        呼叫在线算法单元
        """
        content = {}
        # 使用新协议构造消息
        com_dict = CPCSProtocol.create_get_active_alg_units_request()
        self.pub(com_dict)

    def add_task(self, task_id: str, task_string: str, project_id: int, task_desc: str, 
                 plan_time: str, area: List[List[float]], alg_unit_mac: str) -> None:
        """
        添加任务
        
        Args:
            task_id: 任务ID
            task_string: 任务字符串
            project_id: 项目ID
            task_desc: 任务描述
            plan_time: 计划时间
            area: 区域坐标列表
            alg_unit_mac: 算法单元MAC地址
        """
        # 使用新协议构造消息
        com_dict = CPCSProtocol.create_add_task_request(
            task_id=task_id,
            task_string=task_string,
            project_id=project_id,
            task_desc=task_desc,
            plan_time=plan_time,
            area=area,
            alg_unit_mac=alg_unit_mac
        )
        self.pub(com_dict)
        
    def gen_custom_template_report(self, project_id: int, start_time: str, end_time: str,
                                   map_id_list: List[str], alg_unit_mac: str, report_name: str,
                                   template_file_dict: Dict[str, str], 
                                   image_file_dict: Dict[str, Dict[str, Any]],
                                   area_dict: Dict[str, Dict[str, Any]],
                                   alg_data_request_dict: Dict[str, Dict[str, Any]]) -> None:
        """
        生成自定义模板报告
        
        Args:
            project_id: 项目ID
            start_time: 统计开始时间
            end_time: 统计结束时间
            map_id_list: 区域ID列表
            alg_unit_mac: 指定算法执行单元
            report_name: 报告文件名
            template_file_dict: 报告用到的模板文件字典
            image_file_dict: 报告用到的图片文件字典
            area_dict: 报告用到的区域定义字典
            alg_data_request_dict: 需要算法获取的统计数据字典
        """
        # 使用新协议构造消息
        com_dict = CPCSProtocol.create_gen_custom_template_report_request(
            project_id=project_id,
            start_time=start_time,
            end_time=end_time,
            map_id_list=map_id_list,
            alg_unit_mac=alg_unit_mac,
            report_name=report_name,
            template_file_dict=template_file_dict,
            image_file_dict=image_file_dict,
            area_dict=area_dict,
            alg_data_request_dict=alg_data_request_dict
        )
        self.pub(com_dict)


if __name__ == "__main__":
    host = "47.109.97.43"
    pub_port = '8006'
    pub_client = BoeyeAlgPubClientTest(host=host, port=pub_port)

    pub_client.add_task(
        task_id="000000-0000000000000007241148",
        task_string="pile, carrier, module, road",
        project_id=0,
        task_desc="XJ XMB 测试 2",
        plan_time='2024-12-12 13:18:50',
        area=[
            [87.612457856, 44.619758922],
            [87.631630917, 44.619186279],
            [87.636252305, 44.608111382],
            [87.61982723, 44.606859017]
        ],
        alg_unit_mac='10:0c:29:53:f8:f2'
    )

    # 日报生成
    # content = dict()

    # content['task_string'] = "pile, carrier, module, road"
    # content['project_id'] = 0
    # content['report_type'] = "week"
    # content['start_time'] = '2024-11-12 13:18:50'
    # content['end_time'] = '2024-11-19 13:18:50'
    # content['area'] = [
    #     [121.349774891, 31.018245919],
    #     [121.351754691, 31.01873327],
    #     [121.352183187, 31.0168242],
    #     [121.350090195, 31.016199655]
    # ]

    # add_task_obj = MessageItem.from_info(content, "Boeye/CPCS/GenCustomReport",)
    # com_dict = add_task_obj.make_communication_dict()
    # pub_client.pub(json.dumps(com_dict))