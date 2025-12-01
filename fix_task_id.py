# coding=utf-8
"""
修复construction_tasks表中的task_id字段问题
"""

from app.models.database import get_local_db_connection

def fix_task_id_column():
    """修复task_id字段"""
    connection = get_local_db_connection()
    if connection is None:
        print("❌ 无法连接到数据库")
        return False
    
    try:
        with connection.cursor() as cursor:
            # 选择数据库
            cursor.execute("USE CPCS_WEB_INFO")
            
            # 修改task_id字段，添加默认值
            cursor.execute("ALTER TABLE construction_tasks MODIFY COLUMN task_id VARCHAR(255) NOT NULL DEFAULT ''")
            
        connection.commit()
        connection.close()
        print("✅ 成功修复task_id字段")
        return True
    except Exception as e:
        print(f"❌ 修复task_id字段时出错: {e}")
        connection.close()
        return False

if __name__ == "__main__":
    success = fix_task_id_column()
    if success:
        print("修复完成！")
    else:
        print("修复失败！")