# coding=utf-8
# app/api/__init__.py
from fastapi import APIRouter

# 创建API路由实例
router = APIRouter()

# 导入所有路由模块
from . import devices, drones, projects, plans, tasks, report, routes, pc_info, xlsx_parser
