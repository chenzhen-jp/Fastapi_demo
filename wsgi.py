"""
WSGI应用入口文件，用于生产环境部署
"""

from excel_parser import app

if __name__ == "__main__":
    app.run()