# coding=utf-8
import json
from app.models.device_models import DeviceListCreate

# 测试完整数据
complete_data = {
    "airport_id": "TEST_AIRPORT",
    "pc_mac": "00:11:22:33:44:55",
    "drone_id": "TEST_DRONE",
    "project_id": "1",
    "project_name": "测试项目",
    "desc": "测试设备",
    "server_ip": "192.168.1.100",
    "server_port": 8080
}

print("测试完整数据:")
try:
    device = DeviceListCreate(**complete_data)
    print("✅ 验证通过")
    print(json.dumps(device.model_dump(), ensure_ascii=False, indent=2))
except Exception as e:
    print(f"❌ 验证失败: {e}")

# 测试缺少不同字段的情况
fields_to_test = [
    "airport_id",
    "pc_mac", 
    "drone_id",
    "project_id",
    "project_name",
    "desc",
    "server_ip",
    "server_port"
]

for field in fields_to_test:
    # 创建缺少一个字段的测试数据
    incomplete_data = complete_data.copy()
    del incomplete_data[field]
    
    print(f"\n测试缺少 '{field}' 字段:")
    try:
        device = DeviceListCreate(**incomplete_data)
        print("✅ 验证通过（这不应该发生）")
    except Exception as e:
        print(f"❌ 验证失败（预期）: {e}")

# 测试空字符串的情况
print("\n\n测试空字符串情况:")
empty_string_data = complete_data.copy()
empty_string_data["airport_id"] = ""

try:
    device = DeviceListCreate(**empty_string_data)
    print("✅ 验证通过")
except Exception as e:
    print(f"❌ 验证失败: {e}")