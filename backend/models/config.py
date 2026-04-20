from models import db
from datetime import datetime


class ConfigParam(db.Model):
    """参数配置表"""
    __tablename__ = 'config_params'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    param_module = db.Column(db.String(64), nullable=False)
    param_name = db.Column(db.String(128), nullable=False)
    param_value = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text, nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'paramModule': self.param_module,
            'paramName': self.param_name,
            'paramValue': self.param_value,
            'description': self.description,
        }
