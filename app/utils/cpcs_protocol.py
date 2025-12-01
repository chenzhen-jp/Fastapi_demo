# coding=utf-8
"""
施工进度采集系统（CPCS）通信协议实现
"""
import json
import hashlib
import time
from typing import Dict, Any, List, Optional, Union


class CPCSProtocol:
    """
    施工进度采集系统（CPCS）通信协议实现
    """
    
    HARD_ID = "CPCS"
    PROTOCOL_VERSION = "v1.0.0"
    COMMAND_DOMAIN = "Boeye/CPCS/"
    
    # 消息ID定义
    GET_ACTIVE_ALG_UNITS = "Boeye/CPCS/GetActiveAlgUnits"
    GET_ACTIVE_ALG_UNITS_ACK = "Boeye/CPCS/GetActiveAlgUnitsAck"
    ADD_TASK = "Boeye/CPCS/AddTask"
    ADD_TASK_ACK = "Boeye/CPCS/AddTaskAck"
    STOP_TASK = "Boeye/CPCS/StopTask"
    GEN_CUSTOM_TEMPLATE_REPORT = "Boeye/CPCS/GenCustomTemplateReport"
    GEN_CUSTOM_TEMPLATE_REPORT_ACK = "Boeye/CPCS/GenCustomTemplateReportAck"
    
    @staticmethod
    def _generate_md5(data: str) -> str:
        """
        生成MD5校验码
        
        Args:
            data: 需要计算MD5的数据
            
        Returns:
            MD5校验码
        """
        md5 = hashlib.md5()
        md5.update(data.encode('utf-8'))
        return md5.hexdigest()
    
    @classmethod
    def create_request(cls, msg_id: str, content: Dict[str, Any], 
                       context: str = "", serial: int = 0, token: str = "") -> Dict[str, Any]:
        """
        创建请求协议消息
        
        Args:
            msg_id: 消息ID
            content: 消息内容
            context: 通信上下文
            serial: 流水号
            token: 鉴权令牌
            
        Returns:
            符合协议格式的请求消息字典
        """
        """
        创建请求协议消息
        
        Args:
            msg_id: 消息ID
            content: 消息内容
            context: 通信上下文
            serial: 流水号
            token: 鉴权令牌
            
        Returns:
            符合协议格式的请求消息字典
        """
        # 生成时间戳
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())
        
        # 序列化content用于MD5计算
        content_str = json.dumps(content, separators=(',', ':'), ensure_ascii=False)
        
        # 生成校验码
        check_data = f"{cls.HARD_ID}_{msg_id}_{content_str}"
        check_md5 = cls._generate_md5(check_data)
        
        # 构造请求消息
        request = {
            "hard_id": cls.HARD_ID,
            "version": cls.PROTOCOL_VERSION,
            "msg_id": msg_id,
            "check_md5": check_md5,
            "context": context,
            "serial": serial,
            "token": token,
            "time": timestamp,
            "content": content
        }
        
        return request
    
    @classmethod
    def create_response(cls, msg_id: str, content: Dict[str, Any], result: int = 0,
                        context: str = "", serial: int = 0) -> Dict[str, Any]:
        """
        创建响应协议消息
        
        Args:
            msg_id: 消息ID (需要添加Ack后缀)
            content: 消息内容
            result: 结果码 (非0为错误码)
            context: 通信上下文
            serial: 流水号
            
        Returns:
            符合协议格式的响应消息字典
        """
        """
        创建响应协议消息
        
        Args:
            msg_id: 消息ID (需要添加Ack后缀)
            content: 消息内容
            result: 结果码 (非0为错误码)
            context: 通信上下文
            serial: 流水号
            
        Returns:
            符合协议格式的响应消息字典
        """
        # 生成时间戳
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())
        
        # 序列化content用于MD5计算
        content_str = json.dumps(content, separators=(',', ':'), ensure_ascii=False)
        
        # 生成校验码
        check_data = f"{cls.HARD_ID}_{msg_id}_{content_str}"
        check_md5 = cls._generate_md5(check_data)
        
        # 构造响应消息
        response = {
            "hard_id": cls.HARD_ID,
            "version": cls.PROTOCOL_VERSION,
            "msg_id": msg_id,
            "check_md5": check_md5,
            "context": context,
            "serial": serial,
            "result": result,
            "time": timestamp,
            "content": content
        }
        
        return response
    
    @classmethod
    def create_add_task_request(cls, task_id: str, task_string: str, project_id: int, 
                                task_desc: str, plan_time: str, area: List[List[float]], 
                                alg_unit_mac: str) -> Dict[str, Any]:
        """
        创建添加进度采集任务请求
        
        Args:
            task_id: 任务ID
            task_string: 任务类型字符串 (pile, carrier, module, road)
            project_id: 项目ID
            task_desc: 任务描述
            plan_time: 任务执行时间
            area: 手动输入区域多边形信息 [[经度, 纬度], ...]
            alg_unit_mac: 指定算法执行单元
            
        Returns:
            添加任务请求消息
        """
        """
        创建添加进度采集任务请求
        
        Args:
            task_id: 任务ID
            task_string: 任务类型字符串 (pile, carrier, module, road)
            project_id: 项目ID
            task_desc: 任务描述
            plan_time: 任务执行时间
            area: 手动输入区域多边形信息 [[经度, 纬度], ...]
            alg_unit_mac: 指定算法执行单元
            
        Returns:
            添加任务请求消息
        """
        content = {
            'task_id': task_id,
            'task_string': task_string,
            'project_id': project_id,
            'task_desc': task_desc,
            'plan': plan_time,
            'area': area,
            'alg_unit_mac': alg_unit_mac
        }
        
        return cls.create_request(cls.ADD_TASK, content)
    
    @classmethod
    def create_get_active_alg_units_request(cls) -> Dict[str, Any]:
        """
        创建广播搜寻活跃算法单元请求
        
        Returns:
            获取活跃算法单元请求消息
        """
        """
        创建广播搜寻活跃算法单元请求
        
        Returns:
            获取活跃算法单元请求消息
        """
        content = {}
        return cls.create_request(cls.GET_ACTIVE_ALG_UNITS, content)
    
    @classmethod
    def create_add_task_response(cls, original_msg_id: str, check_md5: str) -> Dict[str, Any]:
        """
        创建添加任务响应
        
        Args:
            original_msg_id: 原始消息ID
            check_md5: 对应原始消息校验码
            
        Returns:
            添加任务响应消息
        """
        """
        创建添加任务响应
        
        Args:
            original_msg_id: 原始消息ID
            check_md5: 对应原始消息校验码
            
        Returns:
            添加任务响应消息
        """
        # 响应消息ID需要添加Ack后缀
        response_msg_id = cls.ADD_TASK_ACK
        
        content = {
            'check_md5': check_md5
        }
        
        return cls.create_response(response_msg_id, content)
    
    @classmethod
    def create_get_active_alg_units_response(cls, original_msg_id: str, check_md5: str) -> Dict[str, Any]:
        """
        创建获取活跃算法单元响应
        
        Args:
            original_msg_id: 原始消息ID
            check_md5: 对应原始消息校验码
            
        Returns:
            获取活跃算法单元响应消息
        """
        """
        创建获取活跃算法单元响应
        
        Args:
            original_msg_id: 原始消息ID
            check_md5: 对应原始消息校验码
            
        Returns:
            获取活跃算法单元响应消息
        """
        # 响应消息ID需要添加Ack后缀
        response_msg_id = cls.GET_ACTIVE_ALG_UNITS_ACK
        
        content = {
            'check_md5': check_md5
        }
        
        return cls.create_response(response_msg_id, content)
    
    @classmethod
    def create_gen_custom_template_report_request(cls, project_id: int, start_time: str, 
                                                  end_time: str, map_id_list: List[str], 
                                                  alg_unit_mac: str, report_name: str,
                                                  template_file_dict: Dict[str, str], 
                                                  image_file_dict: Dict[str, Dict[str, Any]],
                                                  area_dict: Dict[str, Dict[str, Any]],
                                                  alg_data_request_dict: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """
        创建生成自定义模板报告请求
        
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
            
        Returns:
            生成自定义模板报告请求消息
        """
        """
        创建生成自定义模板报告请求
        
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
            
        Returns:
            生成自定义模板报告请求消息
        """
        content = {
            'project_id': project_id,
            'start_time': start_time,
            'end_time': end_time,
            'map_id_list': map_id_list,
            'alg_unit_mac': alg_unit_mac,
            'report_name': report_name,
            'template_file_dict': template_file_dict,
            'image_file_dict': image_file_dict,
            'area_dict': area_dict,
            'alg_data_request_dict': alg_data_request_dict
        }
        
        return cls.create_request(cls.GEN_CUSTOM_TEMPLATE_REPORT, content)
    
    @classmethod
    def create_gen_custom_template_report_response(cls, original_msg_id: str, check_md5: str) -> Dict[str, Any]:
        """
        创建生成自定义模板报告响应
        
        Args:
            original_msg_id: 原始消息ID
            check_md5: 对应原始消息校验码
            
        Returns:
            生成自定义模板报告响应消息
        """
        """
        创建生成自定义模板报告响应
        
        Args:
            original_msg_id: 原始消息ID
            check_md5: 对应原始消息校验码
            
        Returns:
            生成自定义模板报告响应消息
        """
        # 响应消息ID需要添加Ack后缀
        response_msg_id = cls.GEN_CUSTOM_TEMPLATE_REPORT_ACK
        
        content = {
            'check_md5': check_md5
        }
        
        return cls.create_response(response_msg_id, content)


# 使用示例
if __name__ == "__main__":
    # 示例1: 创建添加任务请求
    add_task_request = CPCSProtocol.create_add_task_request(
        task_id="000000-00000000000000099",
        task_string="pile, carrier, module, road",
        project_id=0,
        task_desc="xinjiang south area module scan",
        plan_time="2024-09-12 13:18:50.000",
        area=[
            [87.001, 44.562],
            [87.002, 44.573],
            [87.000, 44.576]
        ],
        alg_unit_mac="8a:8c:50:0f:4a:5b"
    )
    
    print("添加任务请求:")
    print(json.dumps(add_task_request, indent=2, ensure_ascii=False))
    print()
    
    # 示例2: 创建响应消息
    add_task_response = CPCSProtocol.create_add_task_response(
        original_msg_id="Boeye/CPCS/AddTask",
        check_md5=add_task_request['check_md5']
    )
    
    print("添加任务响应:")
    print(json.dumps(add_task_response, indent=2, ensure_ascii=False))
    print()
    
    # 示例3: 创建获取活跃算法单元请求
    active_alg_request = CPCSProtocol.create_get_active_alg_units_request()
    
    print("获取活跃算法单元请求:")
    print(json.dumps(active_alg_request, indent=2, ensure_ascii=False))
    print()
    
    # 示例4: 创建获取活跃算法单元响应
    active_alg_response = CPCSProtocol.create_get_active_alg_units_response(
        original_msg_id="Boeye/CPCS/GetActiveAlgUnits",
        check_md5=active_alg_request['check_md5']
    )
    
    print("获取活跃算法单元响应:")
    print(json.dumps(active_alg_response, indent=2, ensure_ascii=False))
    print()
    
    # 示例5: 创建生成自定义模板报告请求
    gen_report_request = CPCSProtocol.create_gen_custom_template_report_request(
        project_id=0,
        start_time="2025-08-21 00:00:00",
        end_time="2025-08-21 23:59:59",
        map_id_list=["00000-000000000000000001", "00000-000000000000000002"],
        alg_unit_mac="8a:8c:50:0f:4a:5b",
        report_name="日报-20250801",
        template_file_dict={
            "head": "lsjf094jdflkgjawe0tbsfg33",
            "body": "lsjf094jdflkgjawe0tbsfg34",
            "foot": "lsjf094jdflkgjawe0tbsfg35"
        },
        image_file_dict={
            "image1": {"key": "lsjf094jdflkgjawe0tbsfg33", "image_width": 5000, "image_height": 5000},
            "image2": {"key": "lsjf094jdflkgjawe0tbsfg34", "image_width": 5000, "image_height": 5000},
            "image3": {"key": "lsjf094jdflkgjawe0tbsfg35", "image_width": 5000, "image_height": 5000}
        },
        area_dict={
            "bd4": {
                "name": "新疆南区标段 4",
                "map_id": "00000-000000000000000001",
                "area": [
                    [[87.001, 44.562], [87.002, 44.573], [87.000, 44.576]],
                    [[87.001, 44.562], [87.002, 44.573], [87.000, 44.576]]
                ]
            },
            "bd5": {
                "name": "新疆南区标段 5",
                "map_id": "00000-000000000000000001",
                "area": [
                    [[87.001, 44.562], [87.002, 44.573], [87.000, 44.576]],
                    [[87.001, 44.562], [87.002, 44.573], [87.000, 44.576]]
                ]
            }
        },
        alg_data_request_dict={
            "area_bd5_pile_info": {
                "area_key": "bd5",
                "data_type": "pile",
                "scale": 1,
                "unit": "根",
                "diagram": {
                    "need": False,
                    "image_width": 2000,
                    "image_height": 2000,
                    "task_start_time": "2024-09-12 13:18:50",
                    "task_end_time": "2024-09-13 13:18:50"
                },
                "period_list": [
                    {
                        "start": "2024-09-12 13:18:50",
                        "end": "2024-09-13 13:18:50",
                    }
                ]
            }
        }
    )
    
    print("生成自定义模板报告请求:")
    print(json.dumps(gen_report_request, indent=2, ensure_ascii=False))
    print()
    
    # 示例6: 创建生成自定义模板报告响应
    gen_report_response = CPCSProtocol.create_gen_custom_template_report_response(
        original_msg_id="Boeye/CPCS/GenCustomTemplateReport",
        check_md5=gen_report_request['check_md5']
    )
    
    print("生成自定义模板报告响应:")
    print(json.dumps(gen_report_response, indent=2, ensure_ascii=False))