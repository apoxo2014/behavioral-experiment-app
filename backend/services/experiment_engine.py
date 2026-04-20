"""
实验引擎 - 利润计算、概率抽取、认真检测、报酬结算
"""
import random
import json
from models import db
from models.experiment import (ExperimentProgress, Exp1Answer, Exp2Answer,
                                Exp3Round, Exp3AttentionCheck, ExperimentResult)
from services.config_service import (get_config_float, get_config_int,
                                      get_config_json, get_config)


# ==================== 利润计算引擎 ====================

def calculate_profit(business_value, real_demand, purchase_mode,
                     purchase_quantity, is_participate,
                     fixed_price, on_demand_price,
                     sub_base_price, sub_excess_price):
    """
    计算实验3单轮净利润
    business_value: 当期业务价值（万元/万次）
    real_demand: 真实需求（万次）
    purchase_mode: 采购模式 fixed/on_demand/subscription
    purchase_quantity: 采购量（万次）
    is_participate: 是否参与采购
    """
    if not is_participate:
        return 0.0

    if purchase_mode == 'fixed':
        # 固定订阅模式
        cost = fixed_price * purchase_quantity
        if purchase_quantity >= real_demand:
            # 订购量 >= 需求：满足全部需求
            revenue = business_value * real_demand
        else:
            # 订购量 < 需求：只能满足订购量
            revenue = business_value * purchase_quantity
        profit = revenue - cost

    elif purchase_mode == 'on_demand':
        # 按需计费模式
        profit = (business_value - on_demand_price) * real_demand

    elif purchase_mode == 'subscription':
        # 订阅（允许超额）模式
        if purchase_quantity >= real_demand:
            # 订购量 >= 需求
            cost = sub_base_price * purchase_quantity
            revenue = business_value * real_demand
        else:
            # 订购量 < 需求，超额部分按超额价格
            base_cost = sub_base_price * purchase_quantity
            excess = real_demand - purchase_quantity
            excess_cost = sub_excess_price * excess
            cost = base_cost + excess_cost
            revenue = business_value * real_demand
        profit = revenue - cost
    else:
        profit = 0.0

    return round(profit, 4)


def generate_real_demand(seed, round_id):
    """根据种子和轮次生成真实需求"""
    demand_lower = get_config_float('exp3', 'demand_lower')
    demand_upper = get_config_float('exp3', 'demand_upper')
    rng = random.Random(seed * 100 + round_id)
    return round(rng.uniform(demand_lower, demand_upper), 2)


# ==================== 概率抽取 ====================

def lottery_exp1(subject_id, seed):
    """实验1概率抽取：随机选1题，按概率计算收益"""
    answers = Exp1Answer.query.filter_by(subject_id=subject_id).all()
    if not answers:
        return None, 0.0

    questions = get_config_json('exp1', 'questions')
    option_a_amount = get_config_float('exp1', 'option_a_amount')
    option_b_high = get_config_float('exp1', 'option_b_high')
    option_b_low = get_config_float('exp1', 'option_b_low')

    rng = random.Random(seed * 10 + 1)
    selected_q = rng.randint(1, len(answers))

    answer = next((a for a in answers if a.question_id == selected_q), None)
    if not answer:
        return selected_q, 0.0

    question = next((q for q in questions if q['id'] == selected_q), None)
    if not question:
        return selected_q, 0.0

    if answer.choice == 'A':
        payoff = option_a_amount
    else:
        # 方案B：prob_high概率获得high，prob_low概率获得low
        roll = rng.random()
        if roll < question['prob_high']:
            payoff = option_b_high
        else:
            payoff = option_b_low

    return selected_q, round(payoff, 2)


def lottery_exp2(subject_id, seed):
    """
    实验2概率抽取（三域结构）：
    随机选1题，根据所属域读取对应参数，按概率计算收益/损失
    """
    answers = Exp2Answer.query.filter_by(subject_id=subject_id).all()
    if not answers:
        return None, 0.0

    rng = random.Random(seed * 10 + 2)
    selected_q = rng.randint(1, len(answers))

    answer = next((a for a in answers if a.question_id == selected_q), None)
    if not answer:
        return selected_q, 0.0

    domain = answer.domain  # "gain", "loss", "mixed"

    if domain == 'gain':
        config_module = 'exp2_gain'
        questions = get_config_json(config_module, 'questions')
        option_a_amount = get_config_float(config_module, 'option_a_amount')
        option_b_high = get_config_float(config_module, 'option_b_high')
        option_b_low = get_config_float(config_module, 'option_b_low')
        domain_q_id = selected_q  # 题1-7
        question = next((q for q in questions if q['id'] == domain_q_id), None)
        if not question:
            return selected_q, 0.0
        if answer.choice == 'A':
            payoff = option_a_amount
        else:
            roll = rng.random()
            if roll < question['prob_high']:
                payoff = option_b_high
            else:
                payoff = option_b_low

    elif domain == 'loss':
        config_module = 'exp2_loss'
        questions = get_config_json(config_module, 'questions')
        option_a_amount = get_config_float(config_module, 'option_a_amount')
        option_b_high = get_config_float(config_module, 'option_b_high')
        option_b_low = get_config_float(config_module, 'option_b_low')
        domain_q_id = selected_q - 7  # 题8-14 → 域内1-7
        question = next((q for q in questions if q['id'] == domain_q_id), None)
        if not question:
            return selected_q, 0.0
        if answer.choice == 'A':
            payoff = -option_a_amount
        else:
            roll = rng.random()
            if roll < question['prob_high']:
                payoff = -option_b_high
            else:
                payoff = -option_b_low

    elif domain == 'mixed':
        config_module = 'exp2_mixed'
        questions = get_config_json(config_module, 'questions')
        option_a_amount = get_config_float(config_module, 'option_a_amount')
        option_b_gain = get_config_float(config_module, 'option_b_gain')
        option_b_loss = get_config_float(config_module, 'option_b_loss')
        domain_q_id = selected_q - 14  # 题15-21 → 域内1-7
        question = next((q for q in questions if q['id'] == domain_q_id), None)
        if not question:
            return selected_q, 0.0
        if answer.choice == 'A':
            payoff = option_a_amount
        else:
            roll = rng.random()
            if roll < question['prob_gain']:
                payoff = option_b_gain
            else:
                payoff = -option_b_loss
    else:
        return selected_q, 0.0

    return selected_q, round(payoff, 2)


# ==================== 认真检测 ====================

def check_exp1_validity(subject_id):
    """
    实验1认真检测：
    1. 选择不能反复横跳（从A到B后又回到A）
    2. 最后一题不应选A（理性被试在100%概率时应选B）
    """
    answers = Exp1Answer.query.filter_by(subject_id=subject_id).order_by(Exp1Answer.question_id).all()
    if len(answers) < 10:
        return False

    choices = [a.choice for a in answers]

    # 检测反复横跳：出现 A->B->A 模式
    switched_to_b = False
    for i, c in enumerate(choices):
        if c == 'B':
            switched_to_b = True
        elif c == 'A' and switched_to_b:
            return False  # 反复横跳

    # 最后一题选A判定不认真
    if choices[-1] == 'A':
        return False

    return True


def check_exp2_validity(subject_id):
    """
    实验2认真检测（三域结构）：
    对每个域分别检测反复横跳。
    收益域最后一题（80%概率获高收益）不应选A
    损失域最后一题（5%概率损失）不应选A
    混合域最后一题（90%概率获得）不应选A
    """
    answers = Exp2Answer.query.filter_by(subject_id=subject_id).order_by(Exp2Answer.question_id).all()
    if len(answers) < 21:
        return False

    # 按域分组
    gain_answers = [a for a in answers if a.domain == 'gain']
    loss_answers = [a for a in answers if a.domain == 'loss']
    mixed_answers = [a for a in answers if a.domain == 'mixed']

    for domain_answers in [gain_answers, loss_answers, mixed_answers]:
        if len(domain_answers) < 7:
            return False
        choices = [a.choice for a in domain_answers]
        switched_to_b = False
        for c in choices:
            if c == 'B':
                switched_to_b = True
            elif c == 'A' and switched_to_b:
                return False

    # 各域最后一题不应选A
    if gain_answers[-1].choice == 'A':
        return False
    if loss_answers[-1].choice == 'A':
        return False
    if mixed_answers[-1].choice == 'A':
        return False

    return True


def check_exp3_validity(subject_id):
    """
    实验3认真检测：
    1. 订购量不可超过需求预测上限（第5轮认真检测轮除外）
    2. 认真测试题（第5轮要求填99）
    3. 每轮反应时间不小于3秒（第5轮认真检测轮除外）
    """
    attention_check_round = 5  # 认真检测轮次
    rounds = Exp3Round.query.filter_by(subject_id=subject_id).all()
    attention = Exp3AttentionCheck.query.filter_by(subject_id=subject_id).first()

    max_order = get_config_float('exp3', 'max_order_quantity')
    min_time = get_config_int('exp3', 'min_decision_time_ms')

    # 检查订购量（排除认真检测轮，因为该轮要求填99）
    for r in rounds:
        if r.round_id == attention_check_round:
            continue
        if r.is_participate and r.purchase_quantity > max_order:
            return False

    # 检查认真测试题（第5轮是否填了99）
    if not attention or not attention.passed:
        return False

    # 检查反应时间（排除认真检测轮）
    for r in rounds:
        if r.round_id == attention_check_round:
            continue
        if r.decision_time_ms < min_time:
            return False

    return True


# ==================== 报酬结算 ====================

def settle_rewards(subject_id):
    """计算并保存最终报酬"""
    progress = ExperimentProgress.query.filter_by(subject_id=subject_id).first()
    if not progress:
        return None

    seed = progress.random_seed
    base_reward = get_config_float('global', 'base_reward')
    min_payment = get_config_float('global', 'min_total_payment')
    exchange_rate = get_config_float('exp3', 'profit_exchange_rate')

    # 认真检测
    exp1_valid = check_exp1_validity(subject_id)
    exp2_valid = check_exp2_validity(subject_id)
    exp3_valid = check_exp3_validity(subject_id)

    # 实验1抽取
    exp1_q, exp1_payoff = lottery_exp1(subject_id, seed)
    if not exp1_valid:
        exp1_payoff = 0.0

    # 实验2抽取
    exp2_q, exp2_payoff = lottery_exp2(subject_id, seed)
    if not exp2_valid:
        exp2_payoff = 0.0

    # 实验3计算（排除第5轮认真检测轮）
    rounds = Exp3Round.query.filter_by(subject_id=subject_id).all()
    cumulative = sum(r.current_profit for r in rounds if r.round_id != 5) if rounds else 0
    exp3_payoff_virtual = cumulative
    exp3_payoff = round(exp3_payoff_virtual / exchange_rate, 2) if exchange_rate > 0 else 0
    if not exp3_valid:
        exp3_payoff = 0.0

    # 随机选一轮作为展示（从真实轮次中选，排除第5轮认真检测轮）
    rng = random.Random(seed * 10 + 3)
    real_round_ids = [r.round_id for r in rounds if r.round_id != 5]
    exp3_selected = rng.choice(real_round_ids) if real_round_ids else None

    # 总报酬
    total = base_reward + exp1_payoff + exp2_payoff + exp3_payoff
    if total < min_payment:
        total = min_payment

    # 保存结果
    result = ExperimentResult.query.filter_by(subject_id=subject_id).first()
    if not result:
        result = ExperimentResult(subject_id=subject_id)
        db.session.add(result)

    result.exp1_selected_q = exp1_q
    result.exp1_payoff = exp1_payoff
    result.exp2_selected_q = exp2_q
    result.exp2_payoff = exp2_payoff
    result.exp3_selected_round = exp3_selected
    result.exp3_payoff = exp3_payoff
    result.final_total_payment = round(total, 2)
    result.exp1_validity = exp1_valid
    result.exp2_validity = exp2_valid
    result.exp3_validity = exp3_valid

    db.session.commit()
    return result
