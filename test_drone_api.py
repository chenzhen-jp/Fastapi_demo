# coding=utf-8
from app.api.drones import get_drone, update_drone, delete_drone
from app.models.drone_models import DroneUpdate
import asyncio

async def test_drone_api():
    # 测试使用字符串类型的drone_id
    drone_id = "1581F6QAD241500BYEPP"
    
    print(f"测试drone_id: {drone_id}")
    print(f"drone_id类型: {type(drone_id)}")
    
    # 创建一个DroneUpdate模型实例
    drone_update_data = {
        "drone_id": drone_id,
        "camera_id": "CAM_001",
        "model": "Matrice 300 RTK",
        "image_type": "可见光",
        "radius": 5000,
        "task_height_offset": 20,
        "desc": "测试无人机"
    }
    
    drone_update = DroneUpdate(**drone_update_data)
    
    print(f"DroneUpdate模型创建成功: {drone_update.model_dump()}")

# 运行测试
asyncio.run(test_drone_api())