# coding=utf-8
# app/api/report.py
from fastapi import APIRouter, HTTPException, Query, Response, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from ..models.database import get_local_db_connection, get_external_db_connection
import logging
import pymysql

# 添加MongoDB相关导入
from app.utils.pymongodb_database import MongoConfig
from pymongo import MongoClient
import gridfs
from bson import ObjectId
import time
import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ..utils.advanced_websocket_server import send_report_progress

logger = logging.getLogger(__name__)
router = APIRouter()

# 存储正在进行的请求
active_requests = {}

# Pydantic模型定义
class HealthCheckResponse(BaseModel):
    status: str
    database: str
    message: str

class ReportInfoResponse(BaseModel):
    id: int
    report_name: str
    task_id: str
    task_str: str
    create_time: str
    report: str
    project_id: str
    msg_info_id: str

class ReportSearchRequest(BaseModel):
    task_name: Optional[str] = None
    report_type: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None

class CancelRequest(BaseModel):
    requestId: str

# API端点实现
@router.get("/health", response_model=Dict[str, Any])
async def health_check():
    """健康检查端点"""
    # 检查外部数据库连接
    external_connection = get_external_db_connection()
    if external_connection is not None:
        try:
            with external_connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            external_connection.close()
            return {
                'status': 'healthy',
                'database': 'external',
                'message': 'External database connection successful'
            }
        except Exception as e:
            logger.error(f"External database health check failed: {e}")
            external_connection.close()

    # 检查本地数据库连接
    connection = get_local_db_connection()
    if connection is None:
        return {
            'status': 'degraded',
            'database': 'none',
            'message': 'Both database connections failed'
        }

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        connection.close()
        return {
            'status': 'healthy',
            'database': 'local',
            'message': 'Local database connection successful'
        }
    except Exception as e:
        logger.error(f"Local database health check failed: {e}")
        connection.close()
        return {
            'status': 'error',
            'database': 'none',
            'message': 'Both database connections failed'
        }

@router.get("/reports", response_model=Dict[str, Any])
async def get_reports(
    task_name: Optional[str] = None,
    report_type: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    """获取报告信息，从CPCS_PROJECT_INFO数据库中获取"""
    # 获取外部数据库连接配置
    from ..config import Config
    
    # 创建专门用于CPCS_PROJECT_INFO数据库的连接配置
    project_db_config = {
        'host': Config.EXTERNAL_DB_HOST,
        'port': Config.EXTERNAL_DB_PORT,
        'user': Config.EXTERNAL_DB_USER,
        'password': Config.EXTERNAL_DB_PASSWORD,
        'database': 'CPCS_PROJECT_INFO',  # 强制使用CPCS_PROJECT_INFO数据库
        'charset': 'utf8mb4',
        'autocommit': True,
        'connect_timeout': 5,
        'read_timeout': 5,
        'write_timeout': 5
    }
    
    # 尝试连接CPCS_PROJECT_INFO数据库获取报告信息
    try:
        project_connection = pymysql.connect(**project_db_config)
        try:
            with project_connection.cursor(pymysql.cursors.DictCursor) as cursor:
                # 构建查询语句
                sql = "SELECT id, report_name, task_id, task_str, create_time, report, project_id, msg_info_id FROM report_info"
                conditions = []
                params = []
                
                # 添加搜索条件
                if task_name:
                    conditions.append("task_id LIKE %s")
                    params.append(f"%{task_name}%")
                
                if start_date:
                    conditions.append("create_time >= %s")
                    params.append(start_date)
                
                if end_date:
                    conditions.append("create_time <= %s")
                    params.append(end_date)
                
                # 根据报告类型筛选
                if report_type:
                    if report_type == "task":
                        conditions.append("report_name LIKE %s")
                        params.append("%任务%")
                    elif report_type == "daily":
                        conditions.append("(report_name LIKE %s OR report_name LIKE %s)")
                        params.extend(["%日报%", "%日报告%"])
                    elif report_type == "weekly":
                        conditions.append("(report_name LIKE %s OR report_name LIKE %s)")
                        params.extend(["%周报%", "%周报告%"])
                    elif report_type == "monthly":
                        conditions.append("(report_name LIKE %s OR report_name LIKE %s)")
                        params.extend(["%月报%", "%月报告%"])
                
                if conditions:
                    sql += " WHERE " + " AND ".join(conditions)
                
                sql += " ORDER BY create_time DESC"
                
                cursor.execute(sql, params)
                reports = cursor.fetchall()
                
            project_connection.close()
            return {
                'success': True,
                'data': reports,
                'source': 'external'
            }
        except Exception as e:
            logger.error(f"从CPCS_PROJECT_INFO数据库获取报告信息失败: {e}")
            project_connection.close()
            return {
                'success': False,
                'message': f'从CPCS_PROJECT_INFO数据库获取报告信息失败: {str(e)}'
            }
    except Exception as e:
        logger.error(f"连接到CPCS_PROJECT_INFO数据库失败: {e}")
        return {
            'success': False,
            'message': f'连接到CPCS_PROJECT_INFO数据库失败: {str(e)}'
        }

@router.get("/reports/{report_id}", response_model=Dict[str, Any])
async def get_report_by_id(report_id: str):
    """根据ID获取单个报告详情"""
    # 检查ID是否有效
    if not report_id or len(report_id.strip()) == 0:
        return {
            'success': False,
            'message': '无效的报告ID'
        }
    
    # 获取外部数据库连接配置
    from ..config import Config
    
    # 创建专门用于CPCS_PROJECT_INFO数据库的连接配置
    project_db_config = {
        'host': Config.EXTERNAL_DB_HOST,
        'port': Config.EXTERNAL_DB_PORT,
        'user': Config.EXTERNAL_DB_USER,
        'password': Config.EXTERNAL_DB_PASSWORD,
        'database': 'CPCS_PROJECT_INFO',  # 强制使用CPCS_PROJECT_INFO数据库
        'charset': 'utf8mb4',
        'autocommit': True,
        'connect_timeout': 10,  # 增加连接超时时间
        'read_timeout': 10,     # 增加读取超时时间
        'write_timeout': 10     # 增加写入超时时间
    }
    
    # 尝试连接CPCS_PROJECT_INFO数据库获取报告信息
    try:
        project_connection = pymysql.connect(**project_db_config)
        try:
            with project_connection.cursor(pymysql.cursors.DictCursor) as cursor:
                cursor.execute(
                    "SELECT id, report_name, task_id, task_str, create_time, report, project_id, msg_info_id FROM report_info WHERE id = %s",
                    (report_id,)
                )
                report = cursor.fetchone()
                
                if not report:
                    project_connection.close()
                    return {
                        'success': False,
                        'message': '未找到指定的报告'
                    }
                
            project_connection.close()
            return {
                'success': True,
                'data': report,
                'source': 'external'
            }
        except Exception as e:
            logger.error(f"从CPCS_PROJECT_INFO数据库获取报告详情失败: {e}")
            project_connection.close()
            return {
                'success': False,
                'message': f'从CPCS_PROJECT_INFO数据库获取报告详情失败: {str(e)}'
            }
    except Exception as e:
        logger.error(f"连接到CPCS_PROJECT_INFO数据库失败: {e}")
        return {
            'success': False,
            'message': f'连接到CPCS_PROJECT_INFO数据库失败: {str(e)}'
        }

# 添加取消加载端点
@router.post("/reports/cancel-loading")
async def cancel_report_loading(cancel_request: CancelRequest):
    """取消正在进行的报告加载"""
    request_id = cancel_request.requestId
    logger.info(f"收到取消请求: {request_id}")
    
    # 如果请求存在，标记为已取消
    if request_id in active_requests:
        active_requests[request_id]['cancelled'] = True
        logger.info(f"请求 {request_id} 已标记为取消")
        return {"success": True, "message": "请求取消成功"}
    else:
        # 尝试基于时间戳的模糊匹配请求ID
        try:
            # 提取请求ID中的时间戳部分（假设格式为 report-view-{timestamp}-{other}）
            import re
            timestamp_match = re.search(r'report-view-(\d+)', request_id)
            if timestamp_match:
                target_timestamp = int(timestamp_match.group(1))
                # 查找时间戳相近的请求（30秒内的请求）
                matched_requests = []
                for key, value in active_requests.items():
                    key_timestamp_match = re.search(r'report-view-(\d+)', key)
                    if key_timestamp_match:
                        key_timestamp = int(key_timestamp_match.group(1))
                        # 如果时间戳相差在30秒内，则认为是同一请求
                        if abs(key_timestamp - target_timestamp) <= 30000:
                            matched_requests.append(key)
                
                if matched_requests:
                    for req_id in matched_requests:
                        active_requests[req_id]['cancelled'] = True
                        logger.info(f"通过时间戳匹配找到请求 {req_id} 并已标记为取消")
                    return {"success": True, "message": "请求取消成功"}
        except Exception as e:
            logger.warning(f"解析请求ID时间戳时出错: {e}")
        
        logger.info(f"未找到请求 {request_id}")
        return {"success": False, "message": "未找到指定的请求"}

# 添加下载报告端点
@router.get("/reports/{file_id}/download")
async def download_report(request: Request, file_id: str, request_id: Optional[str] = None, reportName: Optional[str] = None):
    """根据文件ID从MongoDB GridFS下载报告文件"""
    logger.info(f"下载报告参数: file_id={file_id}, request_id={request_id}, report_name={reportName}")
    # URL解码report_name参数（如果存在）
    if reportName:
        try:
            import urllib.parse
            reportName = urllib.parse.unquote(reportName)
            logger.info(f"URL解码后的报告名称: {reportName}")
        except Exception as e:
            logger.warning(f"URL解码失败: {e}")
    
    # 如果提供了request_id，注册这个请求
    if request_id:
        active_requests[request_id] = {'cancelled': False, 'start_time': time.time(), 'request_obj': request}
        logger.info(f"注册请求: {request_id}")
    
    client = None
    try:
        # 创建MongoDB连接配置
        mongo_config = MongoConfig()

        # 创建MongoDB客户端连接
        client = MongoClient(
            host=mongo_config.MONGO_HOST,
            port=mongo_config.MONGO_PORT,
            username=mongo_config.MONGO_DB_USERNAME,
            password=mongo_config.MONGO_DB_PASSWORD,
            authSource=mongo_config.MONGO_DB_NAME
        )

        # 测试连接
        client.server_info()
        logger.info(f"MongoDB连接成功，开始查找文件: {file_id}")

        # 获取GridFS数据库
        db = client[mongo_config.MONGO_DB_NAME]
        fs = gridfs.GridFS(db)

        file = None
        # 尝试将ID作为ObjectId处理
        try:
            logger.info(f"尝试通过ObjectId查找文件: {file_id}")
            file = fs.get(ObjectId(file_id))
            logger.info(f"通过ObjectId找到文件: {file_id}")
        except Exception as e1:
            logger.info(f"通过ObjectId查找失败: {e1}")

            # 尝试将ID作为文件名处理
            try:
                logger.info(f"尝试通过文件名查找文件: {file_id}")
                file = fs.get_last_version(filename=file_id)
                logger.info(f"通过文件名找到文件: {file_id}")
            except Exception as e2:
                logger.info(f"通过文件名查找失败: {e2}")

                # 尝试几种可能的文件名变体
                possible_names = [
                    f"{file_id}.pdf",
                    f"report_{file_id}",
                    f"report_{file_id}.pdf"
                ]

                found = False
                for name in possible_names:
                    try:
                        logger.info(f"尝试通过可能的文件名查找文件: {name}")
                        file = fs.get_last_version(filename=name)
                        logger.info(f"通过可能的文件名找到文件: {name}")
                        found = True
                        break
                    except Exception as e3:
                        logger.info(f"通过可能的文件名 {name} 查找失败: {e3}")

                if not found:
                    logger.error(f"未找到ID为 {file_id} 的文件")
                    raise HTTPException(status_code=404, detail=f"未找到ID为 {file_id} 的文件")

        if not file:
            logger.error("文件未找到")
            raise HTTPException(status_code=404, detail="文件未找到")

        # 检查客户端是否已经断开连接
        if await request.is_disconnected():
            logger.info("客户端在读取文件前已断开连接")
            return Response(status_code=499, content="Client disconnected")

        # 读取文件内容
        logger.info(f"开始读取文件内容，文件ID: {file._id}")
        
        # 分块读取文件以支持进度报告
        file_data = await read_file_chunked_for_download(file, request_id, request)
        
        # 如果读取被取消，返回适当的响应
        if file_data is None:
            logger.info("文件读取被取消")
            return Response(status_code=499, content="Request cancelled")
        
        # 确保发送100%完成进度
        if request_id:
            try:
                await send_report_progress(request_id, 100.0)
            except Exception as e:
                logger.warning(f"发送完成进度更新失败: {e}")
        
        logger.info(f"文件读取完成，大小: {len(file_data)} 字节")

        # 再次检查客户端是否已经断开连接
        if await request.is_disconnected():
            logger.info("客户端在读取文件后已断开连接")
            return Response(status_code=499, content="Client disconnected")

        # 获取文件名
        if reportName and reportName.strip() != '':
            logger.info(f"使用传入的报告名称: {reportName}")
            filename = reportName
            # 确保文件名以.pdf结尾
            if not filename.endswith('.pdf'):
                filename = f"{filename}.pdf"
        else:
            logger.info("使用默认文件名")
            filename = getattr(file, 'filename', f"report_{file_id}.pdf") or f"report_{file_id}.pdf"
            if not filename.endswith('.pdf'):
                filename = f"{filename}.pdf"
        
        logger.info(f"最终使用的文件名: {filename}")

        logger.info(f"准备返回文件，文件名: {filename}")
        
        # 保存文件到report_file目录，如果目录不存在则创建
        import os
        report_dir = "report_file"
        if not os.path.exists(report_dir):
            os.makedirs(report_dir)
            logger.info(f"创建目录: {report_dir}")
        
        # 保存文件到指定目录（覆盖已存在的同名文件）
        file_path = os.path.join(report_dir, filename)
        try:
            with open(file_path, "wb") as f:
                f.write(file_data)
            logger.info(f"文件已保存到: {file_path}")
        except Exception as e:
            logger.error(f"保存文件到本地目录时出错: {e}", exc_info=True)
        
        # 正确编码文件名以避免latin-1编码错误
        from urllib.parse import quote
        encoded_filename = quote(filename.encode('utf-8'))
        
        # 返回文件作为响应
        return Response(
            content=file_data,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename*=UTF-8\'\'{encoded_filename}'
            }
        )

    except HTTPException:
        # 重新抛出HTTP异常
        raise
    except Exception as e:
        logger.error(f"下载报告文件时出错: {e}", exc_info=True)
        # 提供更详细的错误信息
        error_detail = f"下载报告文件时失败: {str(e)}"
        raise HTTPException(status_code=500, detail=error_detail)
    finally:
        # 确保关闭MongoDB连接
        if client:
            client.close()
            logger.info("MongoDB连接已关闭")
    
    # 如果所有重试都失败了

# 分块读取文件以支持下载进度报告
async def read_file_chunked_for_download(grid_file, req_id, request):
    chunks = []
    chunk_size = 8192
    total_read = 0
    
    # 获取文件总大小以计算进度
    file_length = getattr(grid_file, 'length', 0)
    
    # 记录初始进度 (0%)
    if file_length > 0 and req_id:
        try:
            await send_report_progress(req_id, 0.0)
        except Exception as e:
            logger.warning(f"发送初始进度报告失败: {e}")
    
    while True:
        # 检查请求是否已被取消
        if req_id and req_id in active_requests and active_requests[req_id]['cancelled']:
            logger.info(f"请求 {req_id} 已被取消，停止读取文件，已读取: {total_read} 字节")
            return None
        
        # 检查客户端是否已经断开连接
        if await request.is_disconnected():
            logger.info(f"客户端在读取文件过程中断开连接，已读取: {total_read} 字节")
            return None
        
        try:
            chunk = grid_file.read(chunk_size)
            if not chunk:
                break
            
            chunks.append(chunk)
            total_read += len(chunk)
            
            # 报告读取进度（每增加1%报告一次）
            if file_length > 0 and req_id:
                progress = (total_read / file_length) * 100
                # 计算上一个报告的进度点
                last_reported_progress = ((total_read - len(chunk)) / file_length) * 100
                # 如果进度增加超过1%，则报告
                if int(progress) > int(last_reported_progress):
                    try:
                        await send_report_progress(req_id, progress)
                    except Exception as e:
                        logger.warning(f"发送进度报告失败: {e}")
                # 发送初始进度 (0%) 和最终进度 (100%)
                elif total_read == len(chunk) and int(progress) == 0:
                    # 发送初始进度
                    try:
                        await send_report_progress(req_id, 0.0)
                    except Exception as e:
                        logger.warning(f"发送初始进度报告失败: {e}")
        except Exception as e:
            logger.error(f"读取文件块时出错: {e}")
            # 检查是否是因为请求被取消导致的错误
            if req_id and req_id in active_requests and active_requests[req_id]['cancelled']:
                logger.info(f"请求 {req_id} 已被取消，读取过程中断，已读取: {total_read} 字节")
                return None
            else:
                # 重新抛出异常
                raise
    
    return b''.join(chunks)


# 添加查看报告端点
@router.get("/reports/{file_id}/view")
async def view_report(request: Request, file_id: str, request_id: Optional[str] = None, report_name: Optional[str] = None):
    """根据文件ID从MongoDB GridFS查看报告文件"""
    client = None
    request_id = str(file_id)
    # 如果提供了request_id，注册这个请求
    if request_id:
        active_requests[request_id] = {'cancelled': False, 'start_time': time.time(), 'request_obj': request}
        logger.info(f"注册请求: {request_id}")
    else:
        # 生成一个request_id以确保可以正确跟踪请求
        request_id = f"report-view-{int(time.time()*1000)}-{hex(id(request))}"
        active_requests[request_id] = {'cancelled': False, 'start_time': time.time(), 'request_obj': request}
        logger.info(f"生成并注册请求: {request_id}")
    
    try:
        # 首先尝试从本地report_file目录查找文件
        import os
        from urllib.parse import unquote
        report_dir = "report_file"
        local_file_path = None
        
        # URL解码report_name参数（如果存在）
        if report_name:
            try:
                report_name = unquote(report_name)
                logger.info(f"URL解码后的报告名称: {report_name}")
            except Exception as e:
                logger.warning(f"URL解码失败: {e}")
        
        if os.path.exists(report_dir):
            # 如果提供了report_name，优先通过report_name查找文件
            if report_name:
                potential_path = os.path.join(report_dir, report_name)
                if os.path.exists(potential_path):
                    local_file_path = potential_path
                    logger.info(f"通过report_name找到本地文件: {local_file_path}")
            
            # 如果没有通过report_name找到文件，则尝试通过file_id查找
            if not local_file_path:
                # 尝试查找与file_id匹配的文件
                for filename in os.listdir(report_dir):
                    # 检查文件名是否包含file_id
                    if file_id in filename:
                        local_file_path = os.path.join(report_dir, filename)
                        logger.info(f"通过file_id找到本地文件: {local_file_path}")
                        break
                
                # 如果没有找到精确匹配，尝试其他可能的文件名
                if not local_file_path:
                    possible_names = [
                        f"{file_id}.pdf",
                        f"report_{file_id}.pdf",
                        f"report_{file_id}"
                    ]
                    
                    for name in possible_names:
                        potential_path = os.path.join(report_dir, name)
                        if os.path.exists(potential_path):
                            local_file_path = potential_path
                            logger.info(f"通过可能的文件名找到本地文件: {local_file_path}")
                            break
        
        # 如果在本地找到了文件，则直接返回本地文件
        if local_file_path and os.path.exists(local_file_path):
            logger.info(f"从本地文件加载报告: {local_file_path}")
            try:
                with open(local_file_path, "rb") as f:
                    file_data = f.read()
                
                # 发送进度更新到前端（模拟100%进度）
                try:
                    await send_report_progress(request_id, 100.0)
                except Exception as e:
                    logger.warning(f"发送进度更新失败: {e}")
                
                filename = os.path.basename(local_file_path)
                logger.info(f"准备返回本地文件用于查看，文件名: {filename}")
                
                # 正确编码文件名以避免latin-1编码错误
                from urllib.parse import quote
                encoded_filename = quote(filename.encode('utf-8'))
                
                # 返回文件作为响应（在浏览器中查看）
                return Response(
                    content=file_data,
                    media_type="application/pdf",
                    headers={
                        "Content-Disposition": f'inline; filename*=UTF-8\'\'{encoded_filename}'
                    }
                )
            except Exception as e:
                logger.error(f"读取本地文件时出错: {e}", exc_info=True)
                # 如果读取本地文件失败，继续尝试从MongoDB加载
        
        # 如果本地没有找到文件，则从MongoDB GridFS加载
        logger.info(f"本地未找到文件，从MongoDB加载文件: {file_id}")
        
        # 创建MongoDB连接配置
        mongo_config = MongoConfig()
        
        # 创建MongoDB客户端连接
        client = MongoClient(
            host=mongo_config.MONGO_HOST,
            port=mongo_config.MONGO_PORT,
            username=mongo_config.MONGO_DB_USERNAME,
            password=mongo_config.MONGO_DB_PASSWORD,
            authSource=mongo_config.MONGO_DB_NAME

        )
        
        # 测试连接
        client.server_info()
        logger.info(f"MongoDB连接成功，开始查找文件: {file_id}")
        
        # 获取GridFS数据库
        db = client[mongo_config.MONGO_DB_NAME]
        fs = gridfs.GridFS(db)
        
        file = None
        # 尝试将ID作为ObjectId处理
        try:
            logger.info(f"尝试通过ObjectId查找文件: {file_id}")
            file = fs.get(ObjectId(file_id))
            logger.info(f"通过ObjectId找到文件: {file_id}")
        except Exception as e1:
            logger.info(f"通过ObjectId查找失败: {e1}")
            
            # 尝试将ID作为文件名处理
            try:
                logger.info(f"尝试通过文件名查找文件: {file_id}")
                file = fs.get_last_version(filename=file_id)
                logger.info(f"通过文件名找到文件: {file_id}")
            except Exception as e2:
                logger.info(f"通过文件名查找失败: {e2}")
                
                # 尝试几种可能的文件名变体
                possible_names = [
                    f"{file_id}.pdf",
                    f"report_{file_id}",
                    f"report_{file_id}.pdf"
                ]
                
                found = False
                for name in possible_names:
                    try:
                        logger.info(f"尝试通过可能的文件名查找文件: {name}")
                        file = fs.get_last_version(filename=name)
                        logger.info(f"通过可能的文件名找到文件: {name}")
                        found = True
                        break
                    except Exception as e3:
                        logger.info(f"通过可能的文件名 {name} 查找失败: {e3}")
                
                if not found:
                    logger.error(f"未找到ID为 {file_id} 的文件")
                    raise HTTPException(status_code=404, detail=f"未找到ID为 {file_id} 的文件")
        
        if not file:
            logger.error("文件未找到")
            raise HTTPException(status_code=404, detail="文件未找到")
        
        # 检查客户端是否已经断开连接
        if await request.is_disconnected():
            logger.info("客户端在读取文件前已断开连接")
            return Response(status_code=499, content="Client disconnected")
        
        # 读取文件内容
        logger.info(f"开始读取文件内容，文件ID: {file._id}")
        
        # 分块读取文件以支持中断
        async def read_file_chunked_async(grid_file, req_id):
            chunks = []
            chunk_size = 8192
            total_read = 0
            
            # 获取文件总大小以计算进度
            file_length = getattr(grid_file, 'length', 0)
            
            # 记录初始进度 (0%)
            if file_length > 0:
                logger.info(f"文件读取进度: 0.0% ({total_read}/{file_length} 字节)")
                # 发送初始进度更新到前端
                try:
                    await send_report_progress(req_id, 0.0)
                except Exception as e:
                    logger.warning(f"发送初始进度更新失败: {e}")
            
            while True:
                # 检查请求是否已被取消
                if req_id and req_id in active_requests and active_requests[req_id]['cancelled']:
                    logger.info(f"请求 {req_id} 已被取消，停止读取文件，已读取: {total_read} 字节")
                    return None
                
                # 检查客户端是否已经断开连接
                if await request.is_disconnected():
                    logger.info(f"客户端在读取文件过程中断开连接，已读取: {total_read} 字节")
                    return None
                
                try:
                    chunk = grid_file.read(chunk_size)
                    if not chunk:
                        break
                    
                    chunks.append(chunk)
                    total_read += len(chunk)
                    
                    # 记录读取进度（每增加1%记录一次）
                    if file_length > 0:
                        progress = (total_read / file_length) * 100
                        # 计算上一个记录的进度点
                        last_recorded_progress = ((total_read - len(chunk)) / file_length) * 100
                        # 如果进度增加超过1%，则记录
                        if int(progress) > int(last_recorded_progress):
                            logger.info(f"文件读取进度: {progress:.1f}% ({total_read}/{file_length} 字节)")
                            # 发送进度更新到前端
                            try:
                                await send_report_progress(req_id, progress)
                            except Exception as e:
                                logger.warning(f"发送进度更新失败: {e}")
                        else:
                            logger.info(f"文件读取进度: {last_recorded_progress:.1f}% ({total_read}/{file_length} 字节)")
                except Exception as e:
                    logger.error(f"读取文件块时出错: {e}")
                    # 检查是否是因为请求被取消导致的错误
                    if req_id and req_id in active_requests and active_requests[req_id]['cancelled']:
                        logger.info(f"请求 {req_id} 已被取消，读取过程中断，已读取: {total_read} 字节")
                        return None
                    else:
                        # 重新抛出异常
                        raise
                
            logger.info(f"文件读取完成，总大小: {total_read} 字节")
            # 发送完成进度更新到前端
            try:
                await send_report_progress(req_id, 100.0)
            except Exception as e:
                logger.warning(f"发送完成进度更新失败: {e}")
            return b''.join(chunks)
        
        # 执行文件读取
        file_data = await read_file_chunked_async(file, request_id)
        
        # 检查读取是否被中断
        if file_data is None:
            return Response(status_code=499, content="Client disconnected")
        
        # 再次检查客户端是否已经断开连接
        if await request.is_disconnected():
            logger.info("客户端在读取文件后已断开连接")
            return Response(status_code=499, content="Client disconnected")
        
        logger.info(f"准备返回文件用于查看")
        
        # 返回文件作为响应（在浏览器中查看）
        return Response(
            content=file_data,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'inline; filename="report_{file_id}.pdf"'
            }
        )
        
    except HTTPException:
        # 重新抛出HTTP异常
        raise
    except asyncio.CancelledError:
        logger.info("请求被取消")
        raise HTTPException(status_code=499, detail="Client disconnected")
    except Exception as e:
        logger.error(f"查看报告文件时出错: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"查看报告文件时出错: {str(e)}")
    finally:
        # 确保关闭MongoDB连接
        if client:
            client.close()
            logger.info("MongoDB连接已关闭")
        
        # 清理已完成的请求（但不要在取消的情况下清理）
        if request_id and request_id in active_requests:
            # 只有在请求正常完成且未被取消时才清理
            if not active_requests[request_id]['cancelled']:
                del active_requests[request_id]
                logger.info(f"清理请求: {request_id}")
    