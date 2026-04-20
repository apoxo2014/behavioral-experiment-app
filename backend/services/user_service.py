"""
用户管理服务 - 被试账号生成、管理员管理
"""
import random
from flask_bcrypt import generate_password_hash, check_password_hash
from models import db
from models.user import Subject
from models.experiment import ExperimentProgress


DEFAULT_ADMIN_USERNAME = 'admin'
DEFAULT_ADMIN_PASSWORD = 'admin123'


def ensure_admin_exists():
    """确保管理员账号存在"""
    admin = Subject.query.filter_by(username=DEFAULT_ADMIN_USERNAME).first()
    if not admin:
        admin = Subject(
            username=DEFAULT_ADMIN_USERNAME,
            password_hash=generate_password_hash(DEFAULT_ADMIN_PASSWORD).decode('utf-8'),
            real_name='系统管理员',
            is_first_login=False,
            is_active_account=True,
            role='admin',
        )
        db.session.add(admin)
        db.session.commit()


def authenticate_user(username: str, password: str):
    """验证用户登录"""
    user = Subject.query.filter_by(username=username).first()
    if user and user.is_active_account and check_password_hash(user.password_hash, password):
        return user
    return None


def batch_create_subjects(count: int, prefix: str = 'S'):
    """批量生成被试账号"""
    created = []
    # 找到当前最大编号
    existing = Subject.query.filter(Subject.username.like(f'{prefix}%'), Subject.role == 'subject').all()
    max_num = 0
    for s in existing:
        try:
            num = int(s.username[len(prefix):])
            max_num = max(max_num, num)
        except (ValueError, IndexError):
            pass

    default_password = '123456'
    pw_hash = generate_password_hash(default_password).decode('utf-8')

    for i in range(1, count + 1):
        num = max_num + i
        username = f'{prefix}{num:04d}'
        subject = Subject(
            username=username,
            password_hash=pw_hash,
            is_first_login=True,
            is_active_account=True,
            role='subject',
        )
        db.session.add(subject)
        db.session.flush()  # 获取id

        # 创建实验进度记录
        progress = ExperimentProgress(
            subject_id=subject.id,
            current_stage='not_started',
            random_seed=random.randint(1, 999999),
        )
        db.session.add(progress)

        created.append({
            'username': username,
            'password': default_password,
        })

    db.session.commit()
    return created


def reset_password(subject_id: int, new_password: str = '123456'):
    """重置被试密码"""
    subject = Subject.query.get(subject_id)
    if subject:
        subject.password_hash = generate_password_hash(new_password).decode('utf-8')
        subject.is_first_login = True
        db.session.commit()
        return True
    return False


def toggle_active(subject_id: int):
    """启用/禁用被试"""
    subject = Subject.query.get(subject_id)
    if subject and subject.role != 'admin':
        subject.is_active_account = not subject.is_active_account
        db.session.commit()
        return True
    return False


def delete_subject(subject_id: int):
    """删除被试及其所有数据"""
    from models.experiment import (Exp1Answer, Exp2Answer, Exp3Round,
                                    Exp3AttentionCheck, ExperimentResult, ExperimentProgress)
    subject = Subject.query.get(subject_id)
    if subject and subject.role != 'admin':
        Exp1Answer.query.filter_by(subject_id=subject_id).delete()
        Exp2Answer.query.filter_by(subject_id=subject_id).delete()
        Exp3Round.query.filter_by(subject_id=subject_id).delete()
        Exp3AttentionCheck.query.filter_by(subject_id=subject_id).delete()
        ExperimentResult.query.filter_by(subject_id=subject_id).delete()
        ExperimentProgress.query.filter_by(subject_id=subject_id).delete()
        db.session.delete(subject)
        db.session.commit()
        return True
    return False


def update_subject_name(subject_id: int, real_name: str):
    """更新被试真实姓名"""
    subject = Subject.query.get(subject_id)
    if subject:
        subject.real_name = real_name
        db.session.commit()
        return True
    return False


def change_password(subject_id: int, old_password: str, new_password: str):
    """修改密码"""
    subject = Subject.query.get(subject_id)
    if subject and check_password_hash(subject.password_hash, old_password):
        subject.password_hash = generate_password_hash(new_password).decode('utf-8')
        subject.is_first_login = False
        db.session.commit()
        return True
    return False


def first_login_setup(subject_id: int, new_password: str, real_name: str):
    """首次登录设置（修改密码+填写姓名）"""
    subject = Subject.query.get(subject_id)
    if subject:
        subject.password_hash = generate_password_hash(new_password).decode('utf-8')
        subject.real_name = real_name
        subject.is_first_login = False
        db.session.commit()
        return True
    return False
