from models import db
from flask_login import UserMixin
from datetime import datetime


class Subject(UserMixin, db.Model):
    """被试用户表"""
    __tablename__ = 'subjects'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    real_name = db.Column(db.String(64), nullable=True)
    is_first_login = db.Column(db.Boolean, default=True, nullable=False)
    is_active_account = db.Column(db.Boolean, default=True, nullable=False)
    role = db.Column(db.String(16), default='subject', nullable=False)  # 'subject' or 'admin'
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_signed_in = db.Column(db.DateTime, nullable=True)

    # 关联
    progress = db.relationship('ExperimentProgress', backref='subject', uselist=False, lazy=True)
    exp1_answers = db.relationship('Exp1Answer', backref='subject', lazy=True)
    exp2_answers = db.relationship('Exp2Answer', backref='subject', lazy=True)
    exp3_rounds = db.relationship('Exp3Round', backref='subject', lazy=True)
    result = db.relationship('ExperimentResult', backref='subject', uselist=False, lazy=True)

    def get_id(self):
        return str(self.id)

    @property
    def is_active(self):
        return self.is_active_account

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'realName': self.real_name,
            'isFirstLogin': self.is_first_login,
            'isActive': self.is_active_account,
            'role': self.role,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
            'lastSignedIn': self.last_signed_in.isoformat() if self.last_signed_in else None,
        }


# Admin复用Subject表，通过role字段区分
Admin = Subject
