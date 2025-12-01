# coding=utf-8
# app/__init__.py
"""
Flask应用工厂模块
"""
from flask import Flask, redirect, send_from_directory  # 导入send_from_directory
from flask_cors import CORS
from app.config import Config
import os


def create_app():
    """
    创建Flask应用实例
    
    Returns:
        Flask: 配置好的Flask应用实例
    """
    # 获取项目根目录
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    template_dir = os.path.join(project_root, 'templates')
    cesium_dir = os.path.join(project_root, 'Cesium')  # Cesium目录路径

    app = Flask(__name__,
                template_folder=template_dir,
                static_folder=template_dir,
                static_url_path='')

    app.config.from_object(Config)

    # 启用CORS
    CORS(app)

    # 注册蓝图
    from .api import bp as api_bp
    from app.api import devices, drones, projects, plans, tasks, report, routes, pc_info
    app.register_blueprint(api_bp, url_prefix='/api')

    # 添加根路径重定向
    @app.route('/')
    def index():
        """根路径重定向到menu.html"""
        return redirect('/menu.html')

    # 添加Cesium静态文件路由
    @app.route('/Cesium/<path:filename>')
    def cesium_files(filename):
        """
        提供Cesium静态文件
        
        Args:
            filename (str): 文件名
            
        Returns:
            Response: 文件响应或404错误
        """
        if os.path.exists(os.path.join(cesium_dir, filename)):
            return send_from_directory(cesium_dir, filename)
        else:
            # 返回404错误
            return "File not found", 404
    @app.route('/data/map/<path:filename>')
    def map_image_files(filename):
        """
        提供 data/map 目录下的离线影像文件
        
        Args:
            filename (str): 文件名
            
        Returns:
            Response: 文件响应或404错误
        """
        # 拼接 data/map 目录的绝对路径
        map_dir = os.path.join(os.getcwd(), 'data', 'map')
        # 检查文件是否存在
        file_path = os.path.join(map_dir, filename)
        if os.path.exists(file_path):
            return send_from_directory(map_dir, filename)
        return "File not found", 404
    @app.route('/data/glb_file/<path:filename>')
    def glb_files(filename):
        """
        提供 data/glb_file 目录下的模型文件
        
        Args:
            filename (str): 文件名
            
        Returns:
            Response: 文件响应或404错误
        """
        # 拼接 data/glb_file 目录的绝对路径
        glb_dir = os.path.join(os.getcwd(), 'data', 'glb_file')
        # 检查文件是否存在
        file_path = os.path.join(glb_dir, filename)
        if os.path.exists(file_path):
            return send_from_directory(glb_dir, filename)
        return "File not found", 404
    @app.route('/data/kml_file/<path:filename>')
    def kml_files(filename):
        """
        提供 data/kml_file 目录下的模型文件
        
        Args:
            filename (str): 文件名
            
        Returns:
            Response: 文件响应或404错误
        """
        # 拼接 data/kml_file 目录的绝对路径
        kml_dir = os.path.join(os.getcwd(), 'data', 'kml_file')
        # 检查文件是否存在
        file_path = os.path.join(kml_dir, filename)
        if os.path.exists(file_path):
            return send_from_directory(kml_dir, filename)
        return "File not found", 404
    @app.route('/data/route_file/<path:filename>')
    def route_files(filename):
        """
        提供 data/route_file 目录下的模型文件
        
        Args:
            filename (str): 文件名
            
        Returns:
            Response: 文件响应或404错误
        """
        # 拼接 data/route_file 目录的绝对路径
        route_dir = os.path.join(os.getcwd(), 'data', 'route_file')
        # 检查文件是否存在
        file_path = os.path.join(route_dir, filename)
        if os.path.exists(file_path):
            return send_from_directory(route_dir, filename)
        return "File not found", 404

    return app
