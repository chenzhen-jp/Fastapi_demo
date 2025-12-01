# coding=utf-8
# app/api/pc_info.py (完整重构)
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from ..models.database import get_local_db_connection, get_external_db_connection
import logging
import pymysql
import json

logger = logging.getLogger(__name__)
router = APIRouter()

# Pydantic模型定义
class PCInfoBase(BaseModel):
    mac: str
    IP: Optional[str] = None
    station_mode: Optional[str] = None
    project_id: Optional[str] = "0"
    map: Optional[str] = ""
    desc: Optional[str] = ""

class PCInfoCreate(PCInfoBase):
    pass

class PCInfoUpdate(PCInfoBase):
    pass

class PCInfoResponse(PCInfoBase):
    id: int

class PCMacResponse(BaseModel):
    mac: str
    desc: Optional[str] = None

# API端点实现
@router.get("/pc_macs", response_model=Dict[str, Any])
async def get_pc_macs():
    """获取所有服务器MAC - 从外部数据库获取"""
    external_connection = get_external_db_connection()
    if external_connection is not None:
        try:
            with external_connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute("SELECT mac, `desc` FROM pc_info")
                pcs = cursor.fetchall()
            external_connection.close()
            logger.info(f"从外部数据库获取到 {len(pcs)} 条服务器MAC记录")
            return {
                'success': True,
                'data': pcs,
                'source': 'external'
            }
        except Exception as e:
            logger.error(f"从外部数据库获取服务器MAC列表失败: {e}")
            external_connection.close()

    return {
        'success': True,
        'data': [],
        'source': 'empty'
    }

@router.get("/pc_info", response_model=Dict[str, Any])
async def get_pc_info():
    """获取所有PC信息 - 优先从外部数据库获取实时设备信息"""
    external_connection = get_external_db_connection()
    if external_connection is not None:
        try:
            with external_connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute("SELECT * FROM pc_info")
                devices = cursor.fetchall()
                logger.info(f"从外部数据库获取到 {len(devices)} 条PC信息记录")
            external_connection.close()
            return {
                'success': True,
                'data': devices,
                'source': 'external'
            }
        except Exception as e:
            logger.error(f"从外部数据库获取PC信息列表失败: {e}")
            external_connection.close()

    connection = get_local_db_connection()
    if connection is None:
        raise HTTPException(status_code=503, detail="数据库连接失败")

    try:
        with connection.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute("SELECT * FROM pc_info")
            devices = cursor.fetchall()
        connection.close()
        return {
            'success': True,
            'data': devices,
            'source': 'local'
        }
    except Exception as e:
        logger.error(f"获取PC信息列表失败: {e}")
        connection.close()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/pc_info", response_model=Dict[str, Any])
async def add_pc_info(pc_info: PCInfoCreate):
    """新增PC信息"""
    connection = get_external_db_connection()
    if connection is None:
        raise HTTPException(status_code=503, detail="数据库连接失败")

    try:
        device_data = pc_info.dict()

        with connection.cursor() as cursor:
            sql = """
            INSERT INTO pc_info (
                mac, IP, station_mode, project_id, map, `desc`
            ) VALUES (
                %(mac)s, %(IP)s, %(station_mode)s, %(project_id)s, %(map)s,
                %(desc)s
            )
            """
            cursor.execute(sql, device_data)
        connection.close()

        return {
            'success': True,
            'message': 'PC信息添加成功'
        }
    except Exception as e:
        logger.error(f"添加PC信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/pc_info/{mac}", response_model=Dict[str, Any])
async def get_pc_info_by_id(mac: str):
    """获取单个PC信息 - 优先从外部数据库获取实时设备信息"""
    external_connection = get_external_db_connection()
    if external_connection is not None:
        try:
            with external_connection.cursor(pymysql.cursors.DictCursor) as cursor:
                sql = "SELECT * FROM pc_info WHERE mac = %s"
                cursor.execute(sql, (mac,))
                device = cursor.fetchone()
            external_connection.close()

            if device:
                return {
                    'success': True,
                    'data': device,
                    'source': 'external'
                }
        except Exception as e:
            logger.error(f"从外部数据库查询PC信息失败: {e}")
            external_connection.close()

    connection = get_local_db_connection()
    if connection is None:
        raise HTTPException(status_code=503, detail="数据库连接失败")

    try:
        with connection.cursor(pymysql.cursors.DictCursor) as cursor:
            sql = "SELECT * FROM pc_info WHERE mac = %s"
            cursor.execute(sql, (mac,))
            device = cursor.fetchone()
        connection.close()

        if device:
            return {
                'success': True,
                'data': device,
                'source': 'local'
            }
        else:
            raise HTTPException(status_code=404, detail="PC信息不存在")
    except Exception as e:
        logger.error(f"查询PC信息失败: {e}")
        connection.close()
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/pc_info/{mac}", response_model=Dict[str, Any])
async def update_pc_info(mac: str, pc_info: PCInfoUpdate):
    """更新PC信息"""
    connection = get_external_db_connection()
    if connection is None:
        raise HTTPException(status_code=503, detail="数据库连接失败")

    try:
        device_data = pc_info.dict()

        with connection.cursor() as cursor:
            update_fields = {k: v for k, v in device_data.items() if k != 'mac'}

            if not update_fields:
                connection.close()
                raise HTTPException(status_code=400, detail="没有需要更新的字段")

            set_clause = ", ".join(
                [f"`{key}` = %({key})s" if key == 'desc' else f"{key} = %({key})s" for key in update_fields.keys()])
            sql = f"UPDATE pc_info SET {set_clause} WHERE mac = %(mac)s"
            update_fields['mac'] = mac

            cursor.execute(sql, update_fields)
        connection.close()

        return {
            'success': True,
            'message': 'PC信息更新成功'
        }
    except Exception as e:
        logger.error(f"更新PC信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/pc_info/{mac}", response_model=Dict[str, Any])
async def delete_pc_info(mac: str):
    """删除PC信息"""
    connection = get_external_db_connection()
    if connection is None:
        raise HTTPException(status_code=503, detail="数据库连接失败")

    try:
        with connection.cursor() as cursor:
            sql = "DELETE FROM pc_info WHERE mac = %s"
            cursor.execute(sql, (mac,))
        connection.close()

        return {
            'success': True,
            'message': 'PC信息删除成功'
        }
    except Exception as e:
        logger.error(f"删除PC信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
