"""
认证路由 - 登录、登出、首次登录设置
"""
from flask import Blueprint, request, jsonify, session
from flask_login import login_user, logout_user, login_required, current_user
from datetime import datetime
from services.user_service import authenticate_user, first_login_setup, change_password

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')

    if not username or not password:
        return jsonify({'success': False, 'message': '请输入用户名和密码'}), 400

    user = authenticate_user(username, password)
    if not user:
        return jsonify({'success': False, 'message': '用户名或密码错误'}), 401

    if not user.is_active_account:
        return jsonify({'success': False, 'message': '账号已被禁用，请联系管理员'}), 403

    user.last_signed_in = datetime.utcnow()
    from models import db
    db.session.commit()

    login_user(user, remember=True)

    return jsonify({
        'success': True,
        'user': user.to_dict(),
    })


@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'success': True})


@auth_bp.route('/me', methods=['GET'])
def me():
    if current_user.is_authenticated:
        return jsonify({
            'success': True,
            'user': current_user.to_dict(),
        })
    return jsonify({'success': False, 'message': '未登录'}), 401


@auth_bp.route('/first-login', methods=['POST'])
@login_required
def first_login():
    """首次登录：修改密码 + 填写真实姓名"""
    data = request.get_json()
    new_password = data.get('newPassword', '')
    real_name = data.get('realName', '').strip()

    if not new_password or len(new_password) < 6:
        return jsonify({'success': False, 'message': '密码长度至少6位'}), 400

    if not real_name:
        return jsonify({'success': False, 'message': '请填写真实姓名'}), 400

    success = first_login_setup(current_user.id, new_password, real_name)
    if success:
        return jsonify({'success': True, 'user': current_user.to_dict()})
    return jsonify({'success': False, 'message': '设置失败'}), 500


@auth_bp.route('/change-password', methods=['POST'])
@login_required
def change_pwd():
    """修改密码"""
    data = request.get_json()
    old_password = data.get('oldPassword', '')
    new_password = data.get('newPassword', '')

    if not new_password or len(new_password) < 6:
        return jsonify({'success': False, 'message': '新密码长度至少6位'}), 400

    success = change_password(current_user.id, old_password, new_password)
    if success:
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': '原密码错误'}), 400
