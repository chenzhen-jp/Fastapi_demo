# Windows生产环境部署方案

## 方案一：使用Waitress（推荐用于Windows）

### 1. 安装Waitress
```bash
pip install waitress
```

### 2. 创建启动脚本 (start_server.py)
```python
from waitress import serve
from excel_parser import app

if __name__ == '__main__':
    serve(app, host='0.0.0.0', port=5000)
```

### 3. 运行服务
```bash
python start_server.py
```

## 方案二：使用Docker（跨平台）

### 1. 创建Dockerfile
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "excel_parser.py"]
```

### 2. 构建并运行
```bash
# 构建镜像
docker build -t excel-parser .

# 运行容器
docker run -d -p 5000:5000 excel-parser
```

## 方案三：使用IIS（仅限Windows Server）

### 1. 安装必要组件
```bash
pip install wfastcgi
```

### 2. 配置web.config
```xml
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <system.webServer>
    <handlers>
      <add name="PythonHandler" path="*" verb="*" 
           modules="FastCgiModule" 
           scriptProcessor="D:\Boeye_project\.venv\Scripts\python.exe|D:\Boeye_project\.venv\Lib\site-packages\wfastcgi.py" 
           resourceType="Unspecified" 
           requireAccess="Script" />
    </handlers>
  </system.webServer>
  <appSettings>
    <add key="WSGI_HANDLER" value="excel_parser.app" />
    <add key="PYTHONPATH" value="D:\Boeye_project" />
  </appSettings>
</configuration>
```

## 方案四：使用PM2（跨平台进程管理器）

### 1. 安装Node.js和PM2
```bash
npm install -g pm2
```

### 2. 创建PM2配置文件 (ecosystem.config.js)
```javascript
module.exports = {
  apps : [{
    name   : "excel-parser",
    script : "./excel_parser.py",
    interpreter: "python",
    env: {
      NODE_ENV: "production",
    }
  }]
}
```

### 3. 启动应用
```bash
pm2 start ecosystem.config.js
```

## 性能优化建议

1. **使用连接池**：
   ```python
   # 在excel_parser.py中添加
   from flask import g
   import sqlite3
   
   DATABASE = 'database.db'
   
   def get_db():
       db = getattr(g, '_database', None)
       if db is None:
           db = g._database = sqlite3.connect(DATABASE)
       return db
   ```

2. **启用缓存**：
   ```bash
   pip install Flask-Caching
   ```

3. **添加日志记录**：
   ```python
   import logging
   from logging.handlers import RotatingFileHandler
   
   if not app.debug:
       file_handler = RotatingFileHandler('logs/excel_parser.log', maxBytes=10240, backupCount=10)
       file_handler.setFormatter(logging.Formatter(
           '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
       ))
       file_handler.setLevel(logging.INFO)
       app.logger.addHandler(file_handler)
       app.logger.setLevel(logging.INFO)
   ```

4. **添加健康检查端点**：
   ```python
   @app.route('/health')
   def health_check():
       return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()}), 200
   ```