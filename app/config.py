# coding=utf-8
# app/config.py
import os


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    
    # 数据库配置
    LOCAL_DB_HOST = os.environ.get('LOCAL_DB_HOST') or 'localhost'
    LOCAL_DB_PORT = int(os.environ.get('LOCAL_DB_PORT') or 3306)
    LOCAL_DB_USER = os.environ.get('LOCAL_DB_USER') or 'boeye'
    LOCAL_DB_PASSWORD = os.environ.get('LOCAL_DB_PASSWORD') or 'bolight3'
    LOCAL_DB_NAME = os.environ.get('LOCAL_DB_NAME') or 'CPCS_WEB_INFO'
    
    EXTERNAL_DB_HOST = os.environ.get('EXTERNAL_DB_HOST') or '47.109.97.43'
    EXTERNAL_DB_PORT = int(os.environ.get('EXTERNAL_DB_PORT') or 10302)
    EXTERNAL_DB_USER = os.environ.get('EXTERNAL_DB_USER') or 'boeye'
    EXTERNAL_DB_PASSWORD = os.environ.get('EXTERNAL_DB_PASSWORD') or 'bolight3'
    EXTERNAL_DB_NAME = os.environ.get('EXTERNAL_DB_NAME') or 'CPCS_ALG_INFO'
