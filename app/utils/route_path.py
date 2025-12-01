# coding=utf-8
import os
import json
import glob
from pathlib import Path
import time

def get_conf_directory():
    """
    获取conf目录的路径
    """
    # 方法1: 假设脚本在项目根目录运行
    conf_dir_relative = "conf"

    # 方法2: 使用绝对路径
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    conf_dir_absolute = os.path.join(project_root, conf_dir_relative)

    return conf_dir_relative, str(conf_dir_absolute)

def get_latest_folder(conf_directory):
    """
    获取conf目录下最新的文件夹
    """
    try:
        if not os.path.exists(conf_directory):
            print(f"目录不存在: {conf_directory}")
            return None

        # 获取所有子目录
        subdirs = []
        for item in os.listdir(conf_directory):
            item_path = os.path.join(conf_directory, item)
            if os.path.isdir(item_path):
                subdirs.append(item_path)

        if not subdirs:
            print("未找到子目录")
            return None

        # 根据修改时间排序，获取最新的文件夹
        subdirs.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        print("子目录列表:", subdirs)
        return subdirs  # 返回所有子目录列表

    except Exception as e:
        print(f"获取最新文件夹时出错: {e}")
        return None

def list_folder_files(folder_path):
    """
    列出指定文件夹下的所有文件
    """
    try:
        if not os.path.exists(folder_path):
            print(f"目录不存在: {folder_path}")
            return []

        print(f"正在扫描目录: {folder_path}")
        files_info = []

        # 递归遍历所有文件
        for root, dirs, files in os.walk(folder_path):
            for file in files:
                file_path = os.path.join(root, file)
                relative_path = os.path.relpath(file_path, folder_path)
                file_size = os.path.getsize(file_path)

                # 获取文件修改时间
                mod_time = os.path.getmtime(file_path)

                files_info.append({
                    'name': file,
                    'path': file_path,
                    'relative_path': relative_path,
                    'size': file_size,
                    'extension': os.path.splitext(file)[1],
                    'modified': mod_time,
                    'modified_str': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(mod_time))
                })

        return files_info

    except Exception as e:
        print(f"扫描目录时出错: {e}")
        return []

def find_files_by_extension(folder_path, extension):
    """
    根据文件扩展名查找文件
    """
    pattern = os.path.join(folder_path, f"**/*{extension}")
    files = glob.glob(pattern, recursive=True)
    return files

def find_json_files(folder_path):
    """
    查找文件夹下的所有JSON文件
    """
    return find_files_by_extension(folder_path, ".json")

def find_kml_files(folder_path):
    """
    查找文件夹下的所有KML文件
    """
    kml_files = find_files_by_extension(folder_path, ".kml")
    kmz_files = find_files_by_extension(folder_path, ".kmz")
    return kml_files + kmz_files

def read_json_file(file_path):
    """
    读取JSON文件
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        return data
    except Exception as e:
        print(f"读取JSON文件 {file_path} 时出错: {e}")
        return None

def analyze_folder_structure(folder_path):
    """
    分析文件夹结构
    """
    print("目录结构分析:")
    print("=" * 50)

    for root, dirs, files in os.walk(folder_path):
        level = root.replace(folder_path, '').count(os.sep)
        indent = ' ' * 2 * level
        print(f"{indent}{os.path.basename(root)}/")

        subindent = ' ' * 2 * (level + 1)
        for file in files:
            print(f"{subindent}{file}")

def get_file_info(file_path):
    """
    获取文件详细信息
    """
    try:
        stat = os.stat(file_path)
        return {
            'size': stat.st_size,
            'modified': stat.st_mtime,
            'created': stat.st_ctime
        }
    except Exception as e:
        print(f"获取文件信息时出错: {e}")
        return None

def search_folder_files(folder_path, search_term):
    """
    在文件夹中搜索包含特定关键词的文件
    """
    matching_files = []
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if search_term.lower() in file.lower():
                matching_files.append(os.path.join(root, file))
    return matching_files

def get_drone_id():
    """
    从 paired_model_data.json 文件中获取无人机ID信息
    """
    drone_id = []
    drone_task_id = []
    drone_route_id = []
    try:
        with open("../paired_model_data.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            print(data['paired_models'])
            for i in range(len(data['paired_models'])):
                drone_id.append(data['paired_models'][i]['drone_id'])
                drone_task_id.append(data['paired_models'][i]['model_2d'])
                drone_route_id.append(data['paired_models'][i]['model_3d'])
            print(drone_id)
            print(drone_task_id)
            print(drone_route_id)
    except FileNotFoundError:
        print("paired_model_data.json 文件未找到")
    except json.JSONDecodeError:
        print("paired_model_data.json 文件格式错误")
    except Exception as e:
        print(f"读取 paired_model_data.json 时出错: {e}")

    return drone_id, drone_task_id, drone_route_id

# 主程序
def get_route_path():
    """
    获取航线路径文件
    返回一个字典，键为无人机ID，值为对应的waypoint.json文件路径
    """
    json_path_file = {}

    conf_rel, conf_abs = get_conf_directory()

    print("Conf目录路径:")
    print(f"  相对路径: {conf_rel}")
    print(f"  绝对路径: {conf_abs}")

    # 确定实际使用的conf目录
    conf_dir = None
    for path in [conf_abs, conf_rel]:
        if os.path.exists(path):
            conf_dir = path
            break

    if not conf_dir:
        print("未找到conf目录")
        return json_path_file

    print(f"\n使用conf目录: {conf_dir}")

    # 获取最新的文件夹
    latest_folders = get_latest_folder(conf_dir)
    if not latest_folders:
        print("未找到最新的文件夹")
        return json_path_file

    print(f"\n最新文件夹: {latest_folders}")

    # 获取无人机ID信息
    drone_id_value, drone_task, drone_route = get_drone_id()
    print(f"  - 无人机ID: {drone_id_value}")
    print(f"  - 无人机任务: {drone_task}")
    print(f"  - 无人机路径: {drone_route}")

    # 遍历所有文件夹
    for i in range(len(latest_folders)):
        filename = latest_folders[i]
        print(f"{i + 1}. {filename}")

        # 遍历所有无人机路径模式
        for j in range(len(drone_route)):
            print(f"  {j + 1}. {drone_route[j]}")

            # 检查文件夹名是否包含无人机路径模式
            if drone_route[j] in filename:
                print(f"    - 无人机ID: {drone_id_value[j]}")
                print(f"    - 无人机任务: {drone_task[j]}")
                print(f"    - 无人机路径: {drone_route[j]}")

                # 查找该文件夹下的JSON文件
                json_files = find_json_files(filename)
                print(f"  JSON 文件: {json_files}")

                # 查找waypoint.json文件
                for json_file in json_files:
                    print(f"\n读取文件: {json_file}")
                    if "waypoint.json" in json_file:
                        # 将无人机ID和对应的文件路径存入字典
                        json_path_file[drone_id_value[j]] = json_file
                        print(f"    找到waypoint文件: {json_file}")

    return json_path_file

# 如果直接运行此脚本
if __name__ == "__main__":
    json_file_all = get_route_path()
    print("所有航线文件路径:")
    print(json_file_all)
