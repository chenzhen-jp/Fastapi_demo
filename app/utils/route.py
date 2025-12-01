# coding=utf-8
"""
航线文件处理工具
用于解析waypoint.json文件并生成航线JSON格式
"""
import json
import os
import sys

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# 设置标准输出编码为UTF-8，避免Windows上的编码问题
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

def parse_waypoint_file(drone_id, file_path):
    """
    解析 waypoint.json 文件，生成带高度和点名称的航线JSON格式

    Args:
        drone_id (str): 无人机ID
        file_path (str): waypoint.json 文件路径

    Returns:
        dict: 包含航线信息的字典
    """
    try:
        # 读取 waypoint.json 文件
        with open(file_path, 'r', encoding='utf-8') as f:
            waypoints_data = json.load(f)

        # 解析航点数据
        waypoints = []
        coordinates = []  # 添加坐标列表用于地图定位
        for i, point in enumerate(waypoints_data):
            # 检查point是否为列表并且长度至少为4
            if not isinstance(point, list) or len(point) < 4:
                print(f"警告: 第{i}个航点数据格式不正确: {point}")
                continue
                
            try:
                # waypoint.json 格式: [经度, 纬度, 高度, 类型]
                longitude = point[0]
                latitude = point[1]
                height = point[2]
                point_type = point[3]
                
                # 检查数据类型
                if not isinstance(longitude, (int, float)) or \
                   not isinstance(latitude, (int, float)) or \
                   not isinstance(height, (int, float)) or \
                   not isinstance(point_type, int):
                    print(f"警告: 第{i}个航点数据类型不正确: {point}")
                    continue

                # 根据类型设置点名称
                if point_type == 0:
                    name = f"拍照点"
                else:
                    name = f"{i}"

                # 创建航点对象
                waypoint = {
                    "name": name,
                    "longitude": longitude,
                    "latitude": latitude,
                    "height": height
                }
                waypoints.append(waypoint)
                
                # 添加坐标到坐标列表
                coordinates.append([longitude, latitude])
            except Exception as e:
                print(f"处理第{i}个航点时出错: {str(e)}, 数据: {point}")
                continue

        # 构建航线数据结构
        route_data = {
            "name": drone_id,
            "waypoints": waypoints,
            "coordinates": coordinates,  # 添加坐标数据用于地图定位
            "options": {
                "color": "#00FFFF",
                "width": 5,
                "glowPower": 0.25,
                "clampToGround": False
            }
        }

        return route_data

    except FileNotFoundError:
        print(f"错误: 找不到文件 {file_path}")
        return None
    except json.JSONDecodeError:
        print(f"错误: {file_path} 不是有效的JSON文件")
        return None
    except Exception as e:
        print(f"解析文件时发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def save_route_to_json(route_data, output_path):
    """
    将航线数据保存为JSON文件

    Args:
        route_data (dict): 航线数据
        output_path (str): 输出文件路径
        
    Returns:
        bool: 保存是否成功
    """
    try:
        # 确保输出目录存在
        output_dir = os.path.dirname(output_path)
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(route_data, f, ensure_ascii=False)
        print(f"航线数据已保存到: {output_path}")
        return True
    except Exception as e:
        print(f"保存文件时发生错误: {str(e)}")
        return False

def convert_waypoint_to_route(drone_id, waypoint_file_path, output_file_path=None):
    """
    将 waypoint.json 转换为航线JSON格式

    Args:
        drone_id (str): 无人机ID
        waypoint_file_path (str): waypoint.json 文件路径
        output_file_path (str, optional): 输出文件路径，默认为同目录下的 route.json
        
    Returns:
        bool: 转换是否成功
    """
    # 解析 waypoint 文件
    route_data = parse_waypoint_file(drone_id,waypoint_file_path)

    if route_data is None:
        return False

    # 设置默认输出路径
    if output_file_path is None:
        # 在同目录下生成 route.json
        dir_name = os.path.dirname(waypoint_file_path)
        output_file_path = os.path.join(dir_name, "route.json")

    # 保存转换后的航线数据
    return save_route_to_json(route_data, output_file_path)

def find_waypoint_files():
    """
    查找所有可能的waypoint.json文件
    
    Returns:
        list: waypoint.json文件路径列表
    """
    waypoint_files = []

    # 查找conf目录下的waypoint.json文件
    conf_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "conf")
    print(f"查找目录: {conf_dir}")
    if os.path.exists(conf_dir):
        for root, dirs, files in os.walk(conf_dir):
            for file in files:
                print(f"找到文件: {file}")
                if "waypoint.json" in file:
                    full_path = os.path.join(root, file)
                    waypoint_files.append(full_path)
                    print(f"添加waypoint文件: {full_path}")
    else:
        print(f"目录不存在: {conf_dir}")

    print(f"找到的waypoint文件: {waypoint_files}")
    return waypoint_files



def generate_route_for_specific_drone(drone_id, drone_path):
    """
    为指定无人机生成航线文件
    
    Args:
        drone_id (str): 无人机ID
        drone_path (str): 无人机路径
        
    Returns:
        bool: 生成是否成功
    """
    print(f"开始为无人机 {drone_id} 生成航线文件...")

    # 如果是测试模式（drone_path为"test"），直接返回False
    if drone_path == "test":
        print(f"测试模式已禁用，无法为无人机 {drone_id} 创建测试航线...")
        return False

    # 查找对应的waypoint.json文件
    waypoint_files = find_waypoint_files()
    print(f"找到 {len(waypoint_files)} 个waypoint.json文件: {waypoint_files}")

    # 检查是否找到文件
    if not waypoint_files:
        print("未找到任何waypoint.json文件")
        return False

    # 根据无人机ID查找对应的文件
    target_file = None
    for waypoint_file in waypoint_files:
        # 检查文件路径是否包含无人机ID
        if drone_path in waypoint_file:
            target_file = waypoint_file
            break
        # 如果路径中找不到，尝试检查文件内容
        try:
            with open(waypoint_file, 'r', encoding='utf-8') as f:
                content = f.read()
                if drone_path in content:
                    target_file = waypoint_file
                    break
        except Exception as e:
            print(f"读取文件 {waypoint_file} 时出错: {e}")
            continue

    if not target_file:
        print(f"未找到无人机 {drone_id} 对应的waypoint.json文件")
        return False

    print(f"找到对应的waypoint文件: {target_file}")

    # 生成输出文件路径到route_file目录
    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "route_file")
    output_file = os.path.join(output_dir, f"{drone_id}_route.json")

    # 转换文件
    if convert_waypoint_to_route(drone_id, target_file, output_file):
        print(f"无人机 {drone_id} 的航线文件生成成功")
        return True
    else:
        print(f"无人机 {drone_id} 的航线文件生成失败")
        return False

def create_test_route(drone_id):
    """
    创建一个测试航线文件（当找不到真实waypoint文件时使用）
    
    Args:
        drone_id (str): 无人机ID
        
    Returns:
        bool: 创建是否成功
    """
    print(f"为无人机 {drone_id} 创建测试航线...")

    # 创建测试航线数据
    test_route = {
        "name": f"航线-{drone_id}",
        "waypoints": [
            {
                "name": "起点",
                "longitude": 87.609556,
                "latitude": 44.629005,
                "height": 100
            },
            {
                "name": "航点1",
                "longitude": 87.610556,
                "latitude": 44.630005,
                "height": 150
            },
            {
                "name": "航点2",
                "longitude": 87.611556,
                "latitude": 44.631005,
                "height": 200
            }
        ],
        "options": {
            "color": "#00FFFF",
            "width": 5,
            "glowPower": 0.25,
            "clampToGround": False
        }
    }

    # 生成输出文件路径到route_file目录
    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "route_file")
    output_file = os.path.join(output_dir, f"{drone_id}_route.json")

    # 保存测试航线
    if save_route_to_json(test_route, output_file):
        print(f"无人机 {drone_id} 的测试航线文件创建成功")
        return True
    else:
        print(f"无人机 {drone_id} 的测试航线文件创建失败")
        return False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        drone_id = sys.argv[1]
        drone_path = sys.argv[2]
        generate_route_for_specific_drone(drone_id, drone_path)

