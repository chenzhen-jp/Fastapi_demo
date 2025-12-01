# coding=utf-8
# coding=utf-8
# core/read_json_data.py
import json
import logging
import os
from datetime import datetime

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def read_json_file(file_path):
    """
    读取JSON文件内容

    Args:
        file_path (str): JSON文件路径

    Returns:
        tuple: (读取成功与否, 数据内容或错误信息)
    """
    try:
        # 检查文件是否存在
        if not os.path.exists(file_path):
            error_msg = f"文件不存在: {file_path}"
            logger.error(f"❌ {error_msg}")
            return False, error_msg

        # 检查文件扩展名
        if not file_path.lower().endswith('.json'):
            error_msg = f"文件不是JSON格式: {file_path}"
            logger.warning(f"⚠️ {error_msg}")

        # 读取JSON文件
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)

        logger.info(f"✅ 成功读取JSON文件: {file_path}")
        logger.info(f"   数据类型: {type(data)}")
        logger.info(f"   数据大小: {len(str(data))} 字符")

        return True, data

    except json.JSONDecodeError as e:
        error_msg = f"JSON格式错误: {e}"
        logger.error(f"❌ {error_msg}")
        return False, error_msg

    except Exception as e:
        error_msg = f"读取文件时发生错误: {e}"
        logger.error(f"❌ {error_msg}")
        return False, error_msg


def read_paired_model_data(file_path):
    """
    读取配对的模型数据JSON文件

    Args:
        file_path (str): JSON文件路径

    Returns:
        tuple: (读取成功与否, 数据内容或错误信息)
    """
    try:
        map_2d_data = []
        success, data = read_json_file(file_path)
        if not success:
            return False, data

        # 检查是否包含配对数据
        if 'paired_models' in data:
            paired_data = data['paired_models']
            logger.info(f"✅ 读取到配对模型数据: {len(paired_data)} 条记录")

            # 显示前几条数据作为示例
            if paired_data:
                logger.info("前3条配对数据示例:")
                for i, item in enumerate(paired_data[:100]):
                    logger.info(f"  {i+1}. 2D: {item.get('model_2d', 'N/A')}, 3D: {item.get('model_3d', 'N/A')}")
                    map_2d_data.append(item.get('model_3d', 'N/A'))
                print(map_2d_data)
            return True, paired_data,map_2d_data
        else:
            error_msg = "文件中不包含配对模型数据"
            logger.warning(f"⚠️ {error_msg}")
            return False, error_msg,map_2d_data

    except Exception as e:
        error_msg = f"处理配对数据时发生错误: {e}"
        logger.error(f"❌ {error_msg}")
        return False, error_msg,map_2d_data


def read_model_data(file_path):
    """
    读取模型数据JSON文件（包含2D和3D数据）

    Args:
        file_path (str): JSON文件路径

    Returns:
        tuple: (读取成功与否, (2D数据列表, 3D数据列表)或错误信息)
    """
    try:
        success, data = read_json_file(file_path)
        if not success:
            return False, data

        # 提取2D和3D数据
        model_2d = data.get('model_2d', [])
        model_3d = data.get('model_3d', [])

        logger.info(f"✅ 读取到2D模型数据: {len(model_2d)} 条记录")
        logger.info(f"✅ 读取到3D模型数据: {len(model_3d)} 条记录")

        # 显示前几条数据作为示例
        if model_2d:
            logger.info("前3条2D数据示例:")
            for i, item in enumerate(model_2d[:3]):
                logger.info(f"  {i+1}. {item}")

        if model_3d:
            logger.info("前3条3D数据示例:")
            for i, item in enumerate(model_3d[:3]):
                logger.info(f"  {i+1}. {item}")

        return True, (model_2d, model_3d)

    except Exception as e:
        error_msg = f"处理模型数据时发生错误: {e}"
        logger.error(f"❌ {error_msg}")
        return False, error_msg


def read_separate_model_files(dir_path):
    """
    读取分离的2D和3D模型数据文件

    Args:
        dir_path (str): 包含JSON文件的目录路径

    Returns:
        tuple: (读取成功与否, (2D数据, 3D数据)或错误信息)
    """
    try:
        if not os.path.exists(dir_path):
            error_msg = f"目录不存在: {dir_path}"
            logger.error(f"❌ {error_msg}")
            return False, error_msg

        if not os.path.isdir(dir_path):
            error_msg = f"路径不是目录: {dir_path}"
            logger.error(f"❌ {error_msg}")
            return False, error_msg

        # 查找目录中的2D和3D文件
        model_2d_files = []
        model_3d_files = []

        for file_name in os.listdir(dir_path):
            if file_name.startswith('model_2d') and file_name.endswith('.json'):
                model_2d_files.append(file_name)
            elif file_name.startswith('model_3d') and file_name.endswith('.json'):
                model_3d_files.append(file_name)

        logger.info(f"在目录 {dir_path} 中找到:")
        logger.info(f"  2D文件: {len(model_2d_files)} 个")
        logger.info(f"  3D文件: {len(model_3d_files)} 个")

        # 读取最新的2D文件
        model_2d_data = []
        if model_2d_files:
            # 按文件名排序，获取最新的文件
            latest_2d_file = sorted(model_2d_files, reverse=True)[0]
            file_path = os.path.join(dir_path, latest_2d_file)
            logger.info(f"读取最新的2D文件: {latest_2d_file}")

            success, data = read_json_file(file_path)
            if success:
                model_2d_data = data.get('models', [])
                logger.info(f"✅ 从 {latest_2d_file} 读取到 {len(model_2d_data)} 条2D数据")
            else:
                logger.error(f"❌ 读取2D文件失败: {data}")

        # 读取最新的3D文件
        model_3d_data = []
        if model_3d_files:
            # 按文件名排序，获取最新的文件
            latest_3d_file = sorted(model_3d_files, reverse=True)[0]
            file_path = os.path.join(dir_path, latest_3d_file)
            logger.info(f"读取最新的3D文件: {latest_3d_file}")

            success, data = read_json_file(file_path)
            if success:
                model_3d_data = data.get('models', [])
                logger.info(f"✅ 从 {latest_3d_file} 读取到 {len(model_3d_data)} 条3D数据")
            else:
                logger.error(f"❌ 读取3D文件失败: {data}")

        return True, (model_2d_data, model_3d_data)

    except Exception as e:
        error_msg = f"读取分离文件时发生错误: {e}"
        logger.error(f"❌ {error_msg}")
        return False, error_msg


def display_json_structure(data, indent=0):
    """
    显示JSON数据结构

    Args:
        data: JSON数据
        indent (int): 缩进级别
    """
    indent_str = "  " * indent

    if isinstance(data, dict):
        print(f"{indent_str}{{")
        for key, value in data.items():
            print(f"{indent_str}  {key}: ", end="")
            if isinstance(value, (dict, list)):
                print()
                display_json_structure(value, indent + 2)
            else:
                print(f"{type(value).__name__} = {value}")
        print(f"{indent_str}}}")
    elif isinstance(data, list):
        print(f"{indent_str}[")
        if data:
            print(f"{indent_str}  ... ({len(data)} items)")
            if len(data) > 0:
                print(f"{indent_str}  [0]: ", end="")
                if isinstance(data[0], (dict, list)):
                    print()
                    display_json_structure(data[0], indent + 2)
                else:
                    print(f"{type(data[0]).__name__} = {data[0]}")
        else:
            print(f"{indent_str}  (empty list)")
        print(f"{indent_str}]")
    else:
        print(f"{indent_str}{type(data).__name__} = {data}")


def main():
    """主函数示例"""
    print("=== JSON文件读取工具 ===\n")

    # 示例3: 读取配对数据文件
    print("3. 读取配对数据文件:")
    file_path = "paired_model_data.json"  # 替换为实际文件路径
    if os.path.exists(file_path):
        success, data, map_2d_data = read_paired_model_data(file_path)
        if success:
            print(f"   配对数据数量: {len(data)}")
            print(f"   配对数据示例: {map_2d_data}")
            return map_2d_data
        else:
            print(f"   读取失败: {data}")
    else:
        print(f"   文件不存在: {file_path}")

    print("\n" + "="*50 + "\n")





# 使用示例
if __name__ == "__main__":
    main()

    # 单独使用示例
    print("\n=== 单独使用示例 ===")

    # 读取特定文件
    file_path = "paired_model_data.json"
    if os.path.exists(file_path):
        success, data = read_json_file(file_path)
        if success:
            print("文件读取成功!")
            # 处理数据...
        else:
            print(f"文件读取失败: {data}")
