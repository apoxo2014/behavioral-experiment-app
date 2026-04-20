#!/usr/bin/env python3
"""
行为实验数据采集工具 - PyInstaller 打包脚本

使用方法:
    python build.py

前置条件:
    1. 已安装 Python 3.9+
    2. 已安装 PyInstaller: pip install pyinstaller
    3. 已构建前端到 static/ 目录: cd frontend && pnpm build
"""
import os
import sys
import subprocess
import shutil

# 项目根目录
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(ROOT_DIR, 'backend')
STATIC_DIR = os.path.join(ROOT_DIR, 'static')
DIST_DIR = os.path.join(ROOT_DIR, 'dist')
BUILD_DIR = os.path.join(ROOT_DIR, 'build')


def check_prerequisites():
    """检查打包前置条件"""
    print("[1/5] 检查前置条件...")

    # 检查 PyInstaller
    try:
        import PyInstaller
        print(f"  ✓ PyInstaller {PyInstaller.__version__}")
    except ImportError:
        print("  ✗ PyInstaller 未安装，正在安装...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pyinstaller'])
        print("  ✓ PyInstaller 已安装")

    # 检查后端依赖
    try:
        import flask
        import flask_sqlalchemy
        import flask_login
        import flask_cors
        import flask_bcrypt
        import openpyxl
        print("  ✓ 所有后端依赖已安装")
    except ImportError as e:
        print(f"  ✗ 缺少依赖: {e}")
        print("  正在安装依赖...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r',
                               os.path.join(ROOT_DIR, 'requirements.txt')])
        print("  ✓ 依赖已安装")

    # 检查前端是否已构建
    index_html = os.path.join(STATIC_DIR, 'index.html')
    if not os.path.exists(index_html):
        print("  ✗ 前端未构建，请先执行: cd frontend && pnpm install && pnpm build")
        sys.exit(1)
    print("  ✓ 前端已构建")


def clean_previous_build():
    """清理上次构建产物"""
    print("[2/5] 清理上次构建产物...")
    for d in [DIST_DIR, BUILD_DIR]:
        if os.path.exists(d):
            shutil.rmtree(d)
            print(f"  已清理 {d}")
    spec_file = os.path.join(ROOT_DIR, 'behavioral_experiment.spec')
    if os.path.exists(spec_file):
        os.remove(spec_file)


def create_spec_file():
    """创建 PyInstaller spec 文件"""
    print("[3/5] 创建打包配置...")

    spec_content = f'''# -*- mode: python ; coding: utf-8 -*-
import os

ROOT = {repr(ROOT_DIR)}
BACKEND = os.path.join(ROOT, 'backend')
STATIC = os.path.join(ROOT, 'static')

a = Analysis(
    [os.path.join(BACKEND, 'app.py')],
    pathex=[BACKEND],
    binaries=[],
    datas=[
        (STATIC, 'static'),
    ],
    hiddenimports=[
        'flask',
        'flask_sqlalchemy',
        'flask_login',
        'flask_cors',
        'flask_bcrypt',
        'openpyxl',
        'sqlalchemy',
        'sqlalchemy.dialects.sqlite',
        'models',
        'models.user',
        'models.experiment',
        'models.config',
        'routes',
        'routes.auth',
        'routes.experiment',
        'routes.admin',
        'routes.export',
        'services',
        'services.config_service',
        'services.experiment_engine',
        'services.user_service',
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'numpy', 'pandas', 'PIL'],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='behavioral_experiment',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    icon=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='behavioral_experiment',
)
'''
    spec_path = os.path.join(ROOT_DIR, 'behavioral_experiment.spec')
    with open(spec_path, 'w', encoding='utf-8') as f:
        f.write(spec_content)
    print(f"  ✓ 已创建 {spec_path}")
    return spec_path


def run_pyinstaller(spec_path):
    """执行 PyInstaller 打包"""
    print("[4/5] 执行 PyInstaller 打包（可能需要几分钟）...")
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--clean',
        '--noconfirm',
        spec_path,
    ]
    result = subprocess.run(cmd, cwd=ROOT_DIR)
    if result.returncode != 0:
        print("  ✗ 打包失败！请检查错误信息。")
        sys.exit(1)
    print("  ✓ 打包完成")


def post_build():
    """打包后处理"""
    print("[5/5] 后处理...")
    app_dir = os.path.join(DIST_DIR, 'behavioral_experiment')

    if not os.path.exists(app_dir):
        print("  ✗ 打包输出目录不存在")
        sys.exit(1)

    # 创建启动脚本（Windows）
    bat_content = '''@echo off
chcp 65001 >nul
echo ========================================
echo   行为实验数据采集工具
echo   启动中，请稍候...
echo ========================================
cd /d "%~dp0"
behavioral_experiment.exe
pause
'''
    with open(os.path.join(app_dir, '启动实验系统.bat'), 'w', encoding='utf-8') as f:
        f.write(bat_content)

    # 创建启动脚本（macOS/Linux）
    sh_content = '''#!/bin/bash
echo "========================================"
echo "  行为实验数据采集工具"
echo "  启动中，请稍候..."
echo "========================================"
cd "$(dirname "$0")"
./behavioral_experiment
'''
    sh_path = os.path.join(app_dir, '启动实验系统.sh')
    with open(sh_path, 'w', encoding='utf-8') as f:
        f.write(sh_content)
    os.chmod(sh_path, 0o755)

    # 统计打包大小
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(app_dir):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            total_size += os.path.getsize(fp)

    size_mb = total_size / (1024 * 1024)
    print(f"\n{'='*50}")
    print(f"  打包成功！")
    print(f"  输出目录: {app_dir}")
    print(f"  总大小: {size_mb:.1f} MB")
    print(f"  ")
    print(f"  Windows: 双击 '启动实验系统.bat'")
    print(f"  macOS/Linux: 运行 './启动实验系统.sh'")
    print(f"{'='*50}")


if __name__ == '__main__':
    print("=" * 50)
    print("  行为实验数据采集工具 - 打包脚本")
    print("=" * 50)
    print()

    check_prerequisites()
    clean_previous_build()
    spec_path = create_spec_file()
    run_pyinstaller(spec_path)
    post_build()
