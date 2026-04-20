"""
行为实验数据采集工具 - Flask后端入口
"""
import os
import sys
import webbrowser
import threading
from flask import Flask, send_from_directory
from flask_cors import CORS
from flask_login import LoginManager

# 确定基础路径（支持PyInstaller打包）
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DB_PATH = os.path.join(BASE_DIR, 'experiment.db')

def create_app():
    app = Flask(__name__,
                static_folder=os.path.join(BASE_DIR, 'static'),
                template_folder=os.path.join(BASE_DIR, 'templates'))

    app.config['SECRET_KEY'] = 'behavioral-experiment-secret-key-2026'
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_PATH}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JSON_AS_ASCII'] = False

    CORS(app)

    # 初始化数据库
    from models import db
    db.init_app(app)

    # 初始化登录管理
    login_manager = LoginManager()
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        from models.user import Subject
        return Subject.query.get(int(user_id))

    # 注册蓝图
    from routes.auth import auth_bp
    from routes.experiment import experiment_bp
    from routes.admin import admin_bp
    from routes.export import export_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(experiment_bp, url_prefix='/api/experiment')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(export_bp, url_prefix='/api/export')

    # 前端静态文件服务
    @app.route('/')
    @app.route('/<path:path>')
    def serve_frontend(path=''):
        static_dir = os.path.join(BASE_DIR, 'static')
        if path and os.path.exists(os.path.join(static_dir, path)):
            return send_from_directory(static_dir, path)
        return send_from_directory(static_dir, 'index.html')

    # 初始化数据库表和默认数据
    with app.app_context():
        from models import db
        db.create_all()
        from services.config_service import init_default_config
        init_default_config()
        from services.user_service import ensure_admin_exists
        ensure_admin_exists()

    return app


def open_browser(port):
    """延迟打开浏览器"""
    import time
    time.sleep(1.5)
    webbrowser.open(f'http://localhost:{port}')


if __name__ == '__main__':
    app = create_app()
    port = 5000
    print(f"\n{'='*50}")
    print(f"  行为实验数据采集工具")
    print(f"  访问地址: http://localhost:{port}")
    print(f"  按 Ctrl+C 停止服务")
    print(f"{'='*50}\n")

    # 自动打开浏览器
    threading.Thread(target=open_browser, args=(port,), daemon=True).start()

    app.run(host='0.0.0.0', port=port, debug=False)
