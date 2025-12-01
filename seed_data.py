# coding=utf-8
# seed_data.py
"""
向数据库添加测试数据的脚本
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.models.database import get_local_db_connection


def seed_database():
    """向数据库添加测试数据"""
    print("开始向数据库添加测试数据...")
    
    # 获取本地数据库连接
    connection = get_local_db_connection()
    if connection is None:
        print("❌ 无法连接到本地数据库")
        return False
    
    try:
        with connection.cursor() as cursor:
            # 使用数据库
            cursor.execute("USE CPCS_WEB_INFO")
            
            # 检查并添加测试数据到airport_info表
            cursor.execute("SELECT COUNT(*) FROM airport_info")
            count = cursor.fetchone()[0]
            if count == 0:
                print("向airport_info表添加测试数据...")
                cursor.execute("""
                    INSERT INTO airport_info 
                    (airport_id, pc_mac, model, drone_id, `desc`, project_id)
                    VALUES
                    ('AIRPORT_001', '00:11:22:33:44:55', 'Model A', 'DRONE_001', '测试机场1', 1),
                    ('AIRPORT_002', 'AA:BB:CC:DD:EE:FF', 'Model B', 'DRONE_002', '测试机场2', 1)
                """)
                print("✅ 成功向airport_info表添加测试数据")
            else:
                print("ℹ️  airport_info表已有数据，跳过添加")
            
            # 检查并添加测试数据到airport_state表
            cursor.execute("SELECT COUNT(*) FROM airport_state")
            count = cursor.fetchone()[0]
            if count == 0:
                print("向airport_state表添加测试数据...")
                cursor.execute("""
                    INSERT INTO airport_state 
                    (airport_id, status)
                    VALUES
                    ('AIRPORT_001', 1),
                    ('AIRPORT_002', 1)
                """)
                print("✅ 成功向airport_state表添加测试数据")
            else:
                print("ℹ️  airport_state表已有数据，跳过添加")
            
            # 检查并添加测试数据到drone_info表
            cursor.execute("SELECT COUNT(*) FROM drone_info")
            count = cursor.fetchone()[0]
            if count == 0:
                print("向drone_info表添加测试数据...")
                cursor.execute("""
                    INSERT INTO drone_info 
                    (drone_id, camera_id, model, image_type, radius, task_height_offset, `desc`)
                    VALUES
                    ('DRONE_001', 'CAM_001', 'DJI Mavic 3', '可见光', '500m', '20m', '测试无人机1'),
                    ('DRONE_002', 'CAM_002', 'DJI Phantom 4', '红外', '300m', '10m', '测试无人机2')
                """)
                print("✅ 成功向drone_info表添加测试数据")
            else:
                print("ℹ️  drone_info表已有数据，跳过添加")
            
            # 检查并添加测试数据到device_info表
            cursor.execute("SELECT COUNT(*) FROM device_info")
            count = cursor.fetchone()[0]
            if count == 0:
                print("向device_info表添加测试数据...")
                cursor.execute("""
                    INSERT INTO device_info 
                    (airport_id, pc_mac, drone_id, project_id, project_name, `desc`, server_ip, server_port)
                    VALUES
                    ('AIRPORT_001', '00:11:22:33:44:55', 'DRONE_001', 'PROJ001', '测试项目', '测试设备1', '192.168.1.100', 8080),
                    ('AIRPORT_002', 'AA:BB:CC:DD:EE:FF', 'DRONE_002', 'PROJ001', '测试项目', '测试设备2', '192.168.1.101', 8080)
                """)
                print("✅ 成功向device_info表添加测试数据")
            else:
                print("ℹ️  device_info表已有数据，跳过添加")
            
            # 检查并添加测试数据到project_data表
            cursor.execute("SELECT COUNT(*) FROM project_data")
            count = cursor.fetchone()[0]
            if count == 0:
                print("向project_data表添加测试数据...")
                cursor.execute("""
                    INSERT INTO project_data 
                    (project_name, project_id, map_name, description)
                    VALUES
                    ('测试项目', 'PROJ001', '测试地图', '这是一个测试项目')
                """)
                print("✅ 成功向project_data表添加测试数据")
            else:
                print("ℹ️  project_data表已有数据，跳过添加")
            
            # 提交事务
            connection.commit()
            
        print("✅ 数据库初始化完成")
        return True
    except Exception as e:
        print(f"❌ 添加测试数据时出错: {e}")
        connection.rollback()
        return False
    finally:
        if connection:
            connection.close()


if __name__ == "__main__":
    success = seed_database()
    if success:
        print("测试数据添加成功！")
    else:
        print("测试数据添加失败！")
        sys.exit(1)