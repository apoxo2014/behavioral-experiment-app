"""
参数配置服务 - 管理实验参数的增删改查及默认值初始化
"""
import json
from models import db
from models.config import ConfigParam

# 默认参数配置
DEFAULT_CONFIGS = [
    # 全局参数
    ('global', 'base_reward', '10', '基础报酬（元），完成实验即可获得'),
    ('global', 'min_total_payment', '10', '最低总报酬（元），结算低于此值按此值发放'),

    # 实验1参数 - HL风险实验
    ('exp1', 'option_a_amount', '2', '方案A的确定金额（元）'),
    ('exp1', 'option_b_high', '5', '方案B的高收益金额（元）'),
    ('exp1', 'option_b_low', '0', '方案B的低收益金额（元）'),
    ('exp1', 'questions', json.dumps([
        {"id": 1, "prob_high": 0.1, "prob_low": 0.9},
        {"id": 2, "prob_high": 0.2, "prob_low": 0.8},
        {"id": 3, "prob_high": 0.3, "prob_low": 0.7},
        {"id": 4, "prob_high": 0.4, "prob_low": 0.6},
        {"id": 5, "prob_high": 0.5, "prob_low": 0.5},
        {"id": 6, "prob_high": 0.6, "prob_low": 0.4},
        {"id": 7, "prob_high": 0.7, "prob_low": 0.3},
        {"id": 8, "prob_high": 0.8, "prob_low": 0.2},
        {"id": 9, "prob_high": 0.9, "prob_low": 0.1},
        {"id": 10, "prob_high": 1.0, "prob_low": 0.0},
    ], ensure_ascii=False), '实验1题目配置（概率列表）'),

    # 实验2参数 - 三域风险决策
    # 收益域（gain）
    ('exp2_gain', 'option_a_amount', '2', '收益域：方案A的确定金额（元）'),
    ('exp2_gain', 'option_b_high', '5', '收益域：方案B的高收益金额（元）'),
    ('exp2_gain', 'option_b_low', '0', '收益域：方案B的低收益金额（元）'),
    ('exp2_gain', 'questions', json.dumps([
        {"id": 1, "prob_high": 0.2, "prob_low": 0.8},
        {"id": 2, "prob_high": 0.3, "prob_low": 0.7},
        {"id": 3, "prob_high": 0.4, "prob_low": 0.6},
        {"id": 4, "prob_high": 0.5, "prob_low": 0.5},
        {"id": 5, "prob_high": 0.6, "prob_low": 0.4},
        {"id": 6, "prob_high": 0.7, "prob_low": 0.3},
        {"id": 7, "prob_high": 0.8, "prob_low": 0.2},
    ], ensure_ascii=False), '收益域题目配置（概率列表）'),

    # 损失域（loss）
    ('exp2_loss', 'option_a_amount', '2', '损失域：方案A的确定损失金额（元）'),
    ('exp2_loss', 'option_b_high', '5', '损失域：方案B的高损失金额（元）'),
    ('exp2_loss', 'option_b_low', '0', '损失域：方案B的低损失金额（元）'),
    ('exp2_loss', 'questions', json.dumps([
        {"id": 1, "prob_high": 0.6, "prob_low": 0.4},
        {"id": 2, "prob_high": 0.5, "prob_low": 0.5},
        {"id": 3, "prob_high": 0.4, "prob_low": 0.6},
        {"id": 4, "prob_high": 0.3, "prob_low": 0.7},
        {"id": 5, "prob_high": 0.2, "prob_low": 0.8},
        {"id": 6, "prob_high": 0.1, "prob_low": 0.9},
        {"id": 7, "prob_high": 0.05, "prob_low": 0.95},
    ], ensure_ascii=False), '损失域题目配置（概率列表）'),

    # 混合域（mixed）
    ('exp2_mixed', 'option_a_amount', '2', '混合域：方案A的确定金额（元）'),
    ('exp2_mixed', 'option_b_gain', '5', '混合域：方案B的获得金额（元）'),
    ('exp2_mixed', 'option_b_loss', '3', '混合域：方案B的损失金额（元）'),
    ('exp2_mixed', 'questions', json.dumps([
        {"id": 1, "prob_gain": 0.3, "prob_loss": 0.7},
        {"id": 2, "prob_gain": 0.4, "prob_loss": 0.6},
        {"id": 3, "prob_gain": 0.5, "prob_loss": 0.5},
        {"id": 4, "prob_gain": 0.6, "prob_loss": 0.4},
        {"id": 5, "prob_gain": 0.7, "prob_loss": 0.3},
        {"id": 6, "prob_gain": 0.8, "prob_loss": 0.2},
        {"id": 7, "prob_gain": 0.9, "prob_loss": 0.1},
    ], ensure_ascii=False), '混合域题目配置（概率列表）'),

    # 实验3参数 - 数据交易情景决策
    ('exp3', 'initial_fund', '500', '企业创始基础资金（万元虚拟币）'),
    ('exp3', 'profit_exchange_rate', '85', '利润折算比例（X万元虚拟币=1元人民币）'),
    ('exp3', 'demand_lower', '10', '需求预测区间下限（万次）'),
    ('exp3', 'demand_upper', '50', '需求预测区间上限（万次）'),
    ('exp3', 'fixed_price', '2.3', '固定订阅价格（万元/万次）'),
    ('exp3', 'on_demand_price', '3.4', '按需计费单价（万元/万次）'),
    ('exp3', 'subscription_base_price', '2.7', '订阅基础价格（万元/万次）'),
    ('exp3', 'subscription_excess_price', '4.1', '订阅超额单价（万元/万次）'),
    ('exp3', 'attention_check_answer', '99', '认真测试题正确答案'),
    ('exp3', 'min_decision_time_ms', '3000', '最短决策时间（毫秒），低于此值判定不认真'),
    ('exp3', 'max_order_quantity', '50', '最大订购量（万次），超过判定不认真'),

    # 实验3按轮次配置
    ('exp3_rounds', 'round_configs', json.dumps([
        {"roundId": 1, "valueLevel": "low", "businessValue": 3.8, "label": "低价值"},
        {"roundId": 2, "valueLevel": "low", "businessValue": 3.8, "label": "低价值"},
        {"roundId": 3, "valueLevel": "medium", "businessValue": 4.4, "label": "中价值"},
        {"roundId": 4, "valueLevel": "medium", "businessValue": 4.4, "label": "中价值"},
        {"roundId": 5, "valueLevel": "high", "businessValue": 5.1, "label": "高价值"},
        {"roundId": 6, "valueLevel": "high", "businessValue": 5.1, "label": "高价值"},
        {"roundId": 7, "valueLevel": "high", "businessValue": 5.1, "label": "高价值"},
    ], ensure_ascii=False), '实验3各轮次配置（按轮次独立配置业务价值，第5轮为认真检测伪装轮）'),
]


def init_default_config():
    """初始化默认参数配置（仅在表为空时执行）"""
    if ConfigParam.query.count() == 0:
        for module, name, value, desc in DEFAULT_CONFIGS:
            param = ConfigParam(
                param_module=module,
                param_name=name,
                param_value=value,
                description=desc,
            )
            db.session.add(param)
        db.session.commit()


def get_config(module: str, name: str) -> str:
    """获取单个配置值"""
    param = ConfigParam.query.filter_by(param_module=module, param_name=name).first()
    return param.param_value if param else None


def get_config_float(module: str, name: str) -> float:
    """获取浮点数配置值"""
    val = get_config(module, name)
    return float(val) if val else 0.0


def get_config_int(module: str, name: str) -> int:
    """获取整数配置值"""
    val = get_config(module, name)
    return int(float(val)) if val else 0


def get_config_json(module: str, name: str):
    """获取JSON配置值"""
    val = get_config(module, name)
    return json.loads(val) if val else None


def get_all_configs():
    """获取所有配置"""
    params = ConfigParam.query.all()
    result = {}
    for p in params:
        if p.param_module not in result:
            result[p.param_module] = {}
        result[p.param_module][p.param_name] = {
            'id': p.id,
            'value': p.param_value,
            'description': p.description,
        }
    return result


def update_config(param_id: int, value: str):
    """更新配置值"""
    param = ConfigParam.query.get(param_id)
    if param:
        param.param_value = value
        db.session.commit()
        return True
    return False
