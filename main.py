# coding=utf-8
# main.py
import os
import sys
import logging
import asyncio
import threading
from fastapi import FastAPI, WebSocket
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# 导入高级WebSocket服务器模块
from app.utils.advanced_websocket_server import main as websocket_main

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建FastAPI应用实例
app = FastAPI()

# WebSocket端点（保留用于兼容性，但实际功能由advanced_websocket_server提供）
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    await websocket.close(code=1000, reason="WebSocket功能已迁移到独立服务器")
    logger.info("客户端尝试连接到旧的WebSocket端点，已引导至新服务器")

# 添加测试无人机数据广播端点
@app.post("/test/broadcast-drone-data")
async def test_broadcast_drone_data(drone_id: str = "1581F6QAD249M00G3GY9"):
    """测试接口，用于广播无人机数据"""
    # 实际的广播由advanced_websocket_server处理
    logger.info(f"测试广播无人机数据: {drone_id} (实际由advanced_websocket_server处理)")
    return {"status": "success", "message": "无人机数据广播请求已发送(由advanced_websocket_server处理)"}

# 获取项目根目录
project_root = os.path.dirname(os.path.abspath(__file__))
template_dir = os.path.join(project_root, 'templates')
cesium_dir = os.path.join(template_dir, 'Cesium')

# 挂载静态文件 - 修复路径冲突问题
# 注意：必须在路由定义之前挂载静态文件
app.mount("/Cesium", StaticFiles(directory=cesium_dir), name="cesium")
app.mount("/templates", StaticFiles(directory=template_dir), name="templates")
app.mount("/data", StaticFiles(directory=os.path.join(project_root, 'data')), name="data")

# 导入所有路由模块
from app.api import devices, drones, projects, plans, tasks, report, routes, pc_info, xlsx_parser

# 包含所有API路由
app.include_router(devices.router, prefix="/api", tags=["devices"])
app.include_router(drones.router, prefix="/api", tags=["drones"])
app.include_router(projects.router, prefix="/api", tags=["projects"])
app.include_router(plans.router, prefix="/api", tags=["plans"])
app.include_router(tasks.router, prefix="/api", tags=["tasks"])
app.include_router(report.router, prefix="/api", tags=["utils"])
app.include_router(routes.router, prefix="/api", tags=["routes"])
app.include_router(pc_info.router, prefix="/api", tags=["pc_info"])
app.include_router(xlsx_parser.router, prefix="/api", tags=["xlsx_parser"])

# 根路径直接返回 menu.html 文件（放在挂载之后）
@app.get("/")
async def index():
    file_path = os.path.join(template_dir, "menu.html")
    logger.info(f"Serving menu.html from root path: {file_path}")
    return FileResponse(file_path)

# 创建一个通用函数来提供HTML文件
async def serve_html_file(filename: str):
    file_path = os.path.join(template_dir, filename)
    logger.info(f"Serving {filename} from /{filename} path: {file_path}")
    return FileResponse(file_path)

# 使用通用函数简化HTML路由
@app.get("/{file_name}.html")
async def serve_html(file_name: str):
    return await serve_html_file(f"{file_name}.html")

@app.get("/xlsx_upload.html")
async def xlsx_upload_html():
    return await serve_html_file("xlsx_upload.html")

@app.get("/test_websocket.html")
async def test_websocket_html():
    return await serve_html_file("test_websocket.html")

@app.get("/simple_test.html")
async def simple_test_html():
    return await serve_html_file("simple_test.html")

@app.get("/reports_enhanced.html")
async def reports_enhanced_html():
    return await serve_html_file("reports_enhanced.html")

def start_websocket():
    try:
        asyncio.run(websocket_main())
    except Exception as e:
        print("WebSocket服务器运行出错: {}".format(e))

@app.on_event("startup")
async def startup_event():
    websocket_thread = threading.Thread(target=start_websocket, daemon=True)
    websocket_thread.start()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)