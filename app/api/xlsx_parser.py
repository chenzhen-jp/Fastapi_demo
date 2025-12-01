# coding=utf-8
# app/api/xlsx_parser.py
"""
XLSX文件解析API模块
"""
import pandas as pd
from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/upload-xlsx")
async def upload_xlsx(file: UploadFile = File(...)):
    """
    上传并解析XLSX文件，返回JSON格式数据（支持多个工作表）
    """
    try:
        # 检查文件类型
        if not file.filename.endswith('.xlsx'):
            raise HTTPException(status_code=400, detail="只支持.xlsx文件格式")

        logger.info(f"开始解析XLSX文件: {file.filename}")
        
        # 读取文件内容
        contents = await file.read()
        
        # 使用pandas解析Excel文件
        excel_file = pd.ExcelFile(contents)
        
        # 获取所有工作表名称
        sheet_names = excel_file.sheet_names
        logger.info(f"检测到 {len(sheet_names)} 个工作表: {sheet_names}")
        
        # 读取所有工作表数据
        all_sheets_data = {}
        for sheet_name in sheet_names:
            # 读取当前工作表
            logger.info(f"正在解析工作表: {sheet_name}")
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            logger.info(f"工作表 '{sheet_name}' 的原始数据:\n{df}")
            
            # 数据预处理：删除全为空值的列
            df = df.dropna(axis=1, how='all')
            
            # 将DataFrame转换为字典列表
            data = df.to_dict('records')
            logger.info(f"工作表 '{sheet_name}' 转换后的数据:\n{data}")
            
            # 处理NaN值，将其替换为None以便JSON序列化
            for record in data:
                logger.info(record)
                for key, value in record.items():
                    logger.info(key)
                    logger.info(value)
                    if pd.isna(value):
                        record[key] = None
            
            # 新增解析逻辑
            processed_data = []
            i = 0
            while i < len(data):
                # 计算当前行的有效数据数量
                current_row_valid_count = sum(1 for v in data[i].values() if v is not None)
                
                # 如果当前行有效数据为0则删除该行
                if current_row_valid_count == 0:
                    i += 1
                    continue
                
                # 检查下一行是否存在以及其有效数据数量
                if i + 1 < len(data):
                    next_row_valid_count = sum(1 for v in data[i+1].values() if v is not None)
                    
                    # 如果当前行有效数据为1，下一行有效数据大于等于1
                    if current_row_valid_count == 1 and next_row_valid_count >= 1:
                        # 当前行作为标题，下一行作为表头
                        title = next(iter(data[i].values()))  # 获取当前行唯一非空值作为标题
                        header = data[i+1]  # 下一行为表头
                        
                        # 查找从下下行开始的数据行
                        table_data = []
                        j = i + 2
                        while j < len(data):
                            row_valid_count = sum(1 for v in data[j].values() if v is not None)
                            # 计算表头中非空值的数量
                            header_non_null_count = len([k for k in header.keys() if header[k] is not None])
                            # 如果行有效数据超过表头非空值数量的一半，则认为是数据行
                            if header_non_null_count > 0 and row_valid_count >= max(1, header_non_null_count // 2):
                                table_data.append(data[j])
                                j += 1
                            else:
                                # 如果遇到空行或无效行，则停止数据收集
                                if row_valid_count == 0:
                                    j += 1  # 跳过空行继续查找
                                else:
                                    break
                        
                        # 添加处理后的表格数据
                        processed_data.append({
                            "title": title,
                            "header": header,
                            "data": table_data
                        })
                        
                        i = j  # 移动到未处理的下一行
                        continue
                
                # 默认添加原始行
                processed_data.append(data[i])
                i += 1
            
            all_sheets_data[sheet_name] = processed_data
            logger.info(f"工作表 '{sheet_name}' 解析完成，共 {len(data)} 行数据")

        logger.info(f"所有工作表解析完成: {list(all_sheets_data.keys())}")
        return {
            "sheet_names": sheet_names,
            "sheets_data": all_sheets_data
        }
    
    except Exception as e:
        logger.error(f"解析XLSX文件时出错: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"解析文件时出错: {str(e)}")