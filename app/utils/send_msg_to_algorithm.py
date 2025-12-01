#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
发送消息到算法端的示例代码
使用我们实现的CPCS协议格式通过ZMQ发送消息
"""

import json
import time
from typing import Dict, Any, List

from .cpcs_protocol import CPCSProtocol
from .task_manager import BoeyeAlgPubClientTest


def send_add_task_message(
    host: str = "47.109.97.43",
    port: str = '8006',
    task_id: str = "000000-00000000000000099",
    task_string: str = "pile, carrier, module, road",
    project_id: int = 0,
    task_desc: str = "测试任务",
    plan_time: str = "2024-09-12 13:18:50.000",
    area: List[List[float]] = None,
    alg_unit_mac: str = "8a:8c:50:0f:4a:5b"
) -> None:
    """
    发送添加任务消息到算法端
    
    Args:
        host: ZMQ服务器主机地址
        port: ZMQ服务器端口
        task_id: 任务ID
        task_string: 任务类型字符串
        project_id: 项目ID
        task_desc: 任务描述
        plan_time: 任务执行时间
        area: 区域坐标列表
        alg_unit_mac: 算法单元MAC地址
    """
    if area is None:
        area = [
            [87.001, 44.562],
            [87.002, 44.573],
            [87.000, 44.576]
        ]
    
    # 创建客户端
    pub_client = BoeyeAlgPubClientTest(host=host, port=port)
    
    # 使用我们实现的协议创建消息
    add_task_request = CPCSProtocol.create_add_task_request(
        task_id=task_id,
        task_string=task_string,
        project_id=project_id,
        task_desc=task_desc,
        plan_time=plan_time,
        area=area,
        alg_unit_mac=alg_unit_mac
    )
    
    # 发送消息
    print("正在发送添加任务消息到算法端...")
    print(f"消息内容: {json.dumps(add_task_request, indent=2, ensure_ascii=False)}")
    
    pub_client.pub(add_task_request)
    
    print("消息已发送!")


def send_get_active_alg_units_message(
    host: str = "47.109.97.43",
    port: str = '8006'
) -> None:
    """
    发送获取活跃算法单元消息到算法端
    
    Args:
        host: ZMQ服务器主机地址
        port: ZMQ服务器端口
    """
    # 创建客户端
    pub_client = BoeyeAlgPubClientTest(host=host, port=port)
    
    # 使用我们实现的协议创建消息
    get_active_request = CPCSProtocol.create_get_active_alg_units_request()
    
    # 发送消息
    print("正在发送获取活跃算法单元消息到算法端...")
    print(f"消息内容: {json.dumps(get_active_request, indent=2, ensure_ascii=False)}")
    
    pub_client.pub(get_active_request)
    
    print("消息已发送!")


def send_gen_custom_template_report_message(
    host: str = "47.109.97.43",
    port: str = '8006',
    project_id: int = 0,
    start_time: str = "2025-08-21 00:00:00",
    end_time: str = "2025-08-21 23:59:59",
    map_id_list: List[str] = None,
    alg_unit_mac: str = "8a:8c:50:0f:4a:5b",
    report_name: str = "日报-20250801",
    template_file_dict: Dict[str, str] = None,
    image_file_dict: Dict[str, Dict[str, Any]] = None,
    area_dict: Dict[str, Dict[str, Any]] = None,
    alg_data_request_dict: Dict[str, Dict[str, Any]] = None
) -> None:
    """
    发送生成自定义模板报告消息到算法端
    
    Args:
        host: ZMQ服务器主机地址
        port: ZMQ服务器端口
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
    if map_id_list is None:
        map_id_list = ["00000-000000000000000001", "00000-000000000000000002"]
    
    if template_file_dict is None:
        template_file_dict = {
            "head": "lsjf094jdflkgjawe0tbsfg33",
            "body": "lsjf094jdflkgjawe0tbsfg34",
            "foot": "lsjf094jdflkgjawe0tbsfg35"
        }
    
    if image_file_dict is None:
        image_file_dict = {}
    
    if area_dict is None:
        area_dict = {}
    
    if alg_data_request_dict is None:
        alg_data_request_dict = {}
    
    # 创建客户端
    pub_client = BoeyeAlgPubClientTest(host=host, port=port)
    
    # 使用我们实现的协议创建消息
    gen_report_request = CPCSProtocol.create_gen_custom_template_report_request(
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
    
    # 发送消息
    print("正在发送生成自定义模板报告消息到算法端...")
    print(f"消息内容: {json.dumps(gen_report_request, indent=2, ensure_ascii=False)}")
    
    pub_client.pub(gen_report_request)
    
    print("消息已发送!")


if __name__ == "__main__":
    # 示例1: 发送添加任务消息
    print("=" * 50)
    print("示例1: 发送添加任务消息")
    print("=" * 50)
    send_add_task_message()
    
    # 等待一段时间再发送下一个消息
    time.sleep(2)
    
    # 示例2: 发送获取活跃算法单元消息
    print("\n" + "=" * 50)
    print("示例2: 发送获取活跃算法单元消息")
    print("=" * 50)
    send_get_active_alg_units_message()
    
    # 等待一段时间再发送下一个消息
    time.sleep(2)
    
    # 示例3: 发送生成自定义模板报告消息
    print("\n" + "=" * 50)
    print("示例3: 发送生成自定义模板报告消息")
    print("=" * 50)
    send_gen_custom_template_report_message()