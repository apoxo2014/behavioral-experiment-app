"""
管理员路由 - 用户管理、参数配置
"""
from functools import wraps
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import db
from models.user import Subject
from models.experiment import ExperimentProgress, ExperimentResult
from services.user_service import (batch_create_subjects, reset_password,
                                    toggle_active, delete_subject, update_subject_name)
from services.config_service import get_all_configs, update_config

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    """管理员权限装饰器"""
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if current_user.role != 'admin':
            return jsonify({'success': False, 'message': '无管理员权限'}), 403
        return f(*args, **kwargs)
    return decorated


# ==================== 用户管理 ====================

@admin_bp.route('/subjects', methods=['GET'])
@admin_required
def list_subjects():
    """获取所有被试列表"""
    subjects = Subject.query.filter_by(role='subject').order_by(Subject.id).all()
    result = []
    for s in subjects:
        progress = ExperimentProgress.query.filter_by(subject_id=s.id).first()
        exp_result = ExperimentResult.query.filter_by(subject_id=s.id).first()
        result.append({
            **s.to_dict(),
            'progress': progress.to_dict() if progress else None,
            'result': exp_result.to_dict() if exp_result else None,
        })
    return jsonify({'success': True, 'subjects': result})


@admin_bp.route('/subjects/batch-create', methods=['POST'])
@admin_required
def batch_create():
    """批量生成被试"""
    data = request.get_json()
    count = data.get('count', 10)
    prefix = data.get('prefix', 'S')

    if count < 1 or count > 500:
        return jsonify({'success': False, 'message': '数量范围1-500'}), 400

    created = batch_create_subjects(count, prefix)
    return jsonify({'success': True, 'created': created, 'count': len(created)})


@admin_bp.route('/subjects/<int:subject_id>/reset-password', methods=['POST'])
@admin_required
def reset_pwd(subject_id):
    """重置被试密码"""
    data = request.get_json() or {}
    new_password = data.get('newPassword', '123456')
    success = reset_password(subject_id, new_password)
    if success:
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': '操作失败'}), 400


@admin_bp.route('/subjects/<int:subject_id>/toggle-active', methods=['POST'])
@admin_required
def toggle(subject_id):
    """启用/禁用被试"""
    success = toggle_active(subject_id)
    if success:
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': '操作失败'}), 400


@admin_bp.route('/subjects/<int:subject_id>', methods=['DELETE'])
@admin_required
def delete(subject_id):
    """删除被试"""
    success = delete_subject(subject_id)
    if success:
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': '操作失败'}), 400


@admin_bp.route('/subjects/<int:subject_id>/update-name', methods=['POST'])
@admin_required
def update_name(subject_id):
    """更新被试姓名"""
    data = request.get_json()
    real_name = data.get('realName', '').strip()
    if not real_name:
        return jsonify({'success': False, 'message': '姓名不能为空'}), 400
    success = update_subject_name(subject_id, real_name)
    if success:
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': '操作失败'}), 400


# ==================== 参数配置 ====================

@admin_bp.route('/configs', methods=['GET'])
@admin_required
def list_configs():
    """获取所有参数配置"""
    configs = get_all_configs()
    return jsonify({'success': True, 'configs': configs})


@admin_bp.route('/configs/<int:param_id>', methods=['PUT'])
@admin_required
def update_config_value(param_id):
    """更新参数值"""
    data = request.get_json()
    value = data.get('value')
    if value is None:
        return jsonify({'success': False, 'message': '参数值不能为空'}), 400

    success = update_config(param_id, str(value))
    if success:
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': '参数不存在'}), 404


# ==================== 统计概览 ====================

@admin_bp.route('/stats', methods=['GET'])
@admin_required
def get_stats():
    """获取实验统计概览"""
    total_subjects = Subject.query.filter_by(role='subject').count()
    active_subjects = Subject.query.filter_by(role='subject', is_active_account=True).count()

    completed = ExperimentProgress.query.filter_by(current_stage='completed').count()
    in_progress = ExperimentProgress.query.filter(
        ExperimentProgress.current_stage != 'not_started',
        ExperimentProgress.current_stage != 'completed'
    ).count()
    not_started = ExperimentProgress.query.filter_by(current_stage='not_started').count()

    return jsonify({
        'success': True,
        'stats': {
            'totalSubjects': total_subjects,
            'activeSubjects': active_subjects,
            'completed': completed,
            'inProgress': in_progress,
            'notStarted': not_started,
        }
    })
