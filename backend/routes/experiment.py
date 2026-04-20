"""
实验路由 - 实验流程控制、答案提交、进度管理
"""
import time
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import db
from models.experiment import (ExperimentProgress, Exp1Answer, Exp2Answer,
                                Exp3Round, Exp3AttentionCheck, ExperimentResult)
from services.config_service import (get_config_json, get_config_float, get_config_int, get_config)
from services.experiment_engine import (calculate_profit, generate_real_demand,
                                         lottery_exp1, lottery_exp2,
                                         settle_rewards)

experiment_bp = Blueprint('experiment', __name__)


# ==================== 进度管理 ====================

@experiment_bp.route('/progress', methods=['GET'])
@login_required
def get_progress():
    """获取当前被试的实验进度"""
    progress = ExperimentProgress.query.filter_by(subject_id=current_user.id).first()
    if not progress:
        return jsonify({'success': False, 'message': '未找到实验进度'}), 404

    result = ExperimentResult.query.filter_by(subject_id=current_user.id).first()

    return jsonify({
        'success': True,
        'progress': progress.to_dict(),
        'result': result.to_dict() if result else None,
    })


@experiment_bp.route('/consent', methods=['POST'])
@login_required
def agree_consent():
    """同意知情同意书"""
    progress = ExperimentProgress.query.filter_by(subject_id=current_user.id).first()
    if not progress:
        return jsonify({'success': False, 'message': '未找到实验进度'}), 404

    progress.consent_agreed = True
    if progress.current_stage == 'not_started':
        progress.current_stage = 'exp1_intro'
        progress.start_time = int(time.time() * 1000)
    db.session.commit()

    return jsonify({'success': True, 'progress': progress.to_dict()})


@experiment_bp.route('/advance-stage', methods=['POST'])
@login_required
def advance_stage():
    """推进实验阶段"""
    data = request.get_json()
    target_stage = data.get('targetStage')

    progress = ExperimentProgress.query.filter_by(subject_id=current_user.id).first()
    if not progress:
        return jsonify({'success': False, 'message': '未找到实验进度'}), 404

    # 定义合法的阶段转换
    valid_transitions = {
        'not_started': ['exp1_intro'],
        'exp1_intro': ['exp1_test'],
        'exp1_test': ['exp1_running'],
        'exp1_running': ['exp1_result'],
        'exp1_result': ['exp2_intro'],
        'exp2_intro': ['exp2_test'],
        'exp2_test': ['exp2_running'],
        'exp2_running': ['exp2_result'],
        'exp2_result': ['exp3_intro'],
        'exp3_intro': ['exp3_test'],
        'exp3_test': ['exp3_running'],
        'exp3_running': ['exp3_result'],
        'exp3_result': ['completed'],
    }

    allowed = valid_transitions.get(progress.current_stage, [])
    if target_stage not in allowed:
        return jsonify({
            'success': False,
            'message': f'无法从 {progress.current_stage} 跳转到 {target_stage}'
        }), 400

    progress.current_stage = target_stage
    progress.current_question_num = 0

    if target_stage == 'completed':
        progress.end_time = int(time.time() * 1000)
        # 结算报酬
        settle_rewards(current_user.id)

    db.session.commit()
    return jsonify({'success': True, 'progress': progress.to_dict()})


# ==================== 实验1 API ====================

@experiment_bp.route('/exp1/questions', methods=['GET'])
@login_required
def get_exp1_questions():
    """获取实验1题目配置"""
    questions = get_config_json('exp1', 'questions')
    option_a = get_config_float('exp1', 'option_a_amount')
    option_b_high = get_config_float('exp1', 'option_b_high')
    option_b_low = get_config_float('exp1', 'option_b_low')

    return jsonify({
        'success': True,
        'questions': questions,
        'optionA': option_a,
        'optionBHigh': option_b_high,
        'optionBLow': option_b_low,
    })


@experiment_bp.route('/exp1/submit', methods=['POST'])
@login_required
def submit_exp1_answer():
    """提交实验1单题答案"""
    data = request.get_json()
    question_id = data.get('questionId')
    choice = data.get('choice')
    q_start_time = data.get('qStartTime')
    q_end_time = data.get('qEndTime')
    decision_time_ms = data.get('decisionTimeMs')

    if not all([question_id, choice, q_start_time, q_end_time, decision_time_ms is not None]):
        return jsonify({'success': False, 'message': '参数不完整'}), 400

    # 检查是否重复提交
    existing = Exp1Answer.query.filter_by(
        subject_id=current_user.id, question_id=question_id
    ).first()
    if existing:
        return jsonify({'success': False, 'message': '该题已提交'}), 400

    answer = Exp1Answer(
        subject_id=current_user.id,
        question_id=question_id,
        choice=choice,
        q_start_time=q_start_time,
        q_end_time=q_end_time,
        decision_time_ms=decision_time_ms,
    )
    db.session.add(answer)

    # 更新进度
    progress = ExperimentProgress.query.filter_by(subject_id=current_user.id).first()
    if progress:
        progress.current_question_num = question_id

    db.session.commit()

    return jsonify({'success': True, 'questionId': question_id})


@experiment_bp.route('/exp1/result', methods=['GET'])
@login_required
def get_exp1_result():
    """获取实验1抽取结果"""
    progress = ExperimentProgress.query.filter_by(subject_id=current_user.id).first()
    if not progress:
        return jsonify({'success': False}), 404

    selected_q, payoff = lottery_exp1(current_user.id, progress.random_seed)

    # 获取被选中题目的详细信息
    answer = Exp1Answer.query.filter_by(
        subject_id=current_user.id, question_id=selected_q
    ).first()
    questions = get_config_json('exp1', 'questions')
    question = next((q for q in questions if q['id'] == selected_q), None)

    return jsonify({
        'success': True,
        'selectedQuestion': selected_q,
        'choice': answer.choice if answer else None,
        'payoff': payoff,
        'questionDetail': question,
    })


# ==================== 实验2 API ====================

@experiment_bp.route('/exp2/questions', methods=['GET'])
@login_required
def get_exp2_questions():
    """获取实验2题目配置（三域结构：收益域7题+损失域7题+混合域7题=21题）"""
    # 收益域参数
    gain_questions = get_config_json('exp2_gain', 'questions')
    gain_a = get_config_float('exp2_gain', 'option_a_amount')
    gain_b_high = get_config_float('exp2_gain', 'option_b_high')
    gain_b_low = get_config_float('exp2_gain', 'option_b_low')

    # 损失域参数
    loss_questions = get_config_json('exp2_loss', 'questions')
    loss_a = get_config_float('exp2_loss', 'option_a_amount')
    loss_b_high = get_config_float('exp2_loss', 'option_b_high')
    loss_b_low = get_config_float('exp2_loss', 'option_b_low')

    # 混合域参数
    mixed_questions = get_config_json('exp2_mixed', 'questions')
    mixed_a = get_config_float('exp2_mixed', 'option_a_amount')
    mixed_b_gain = get_config_float('exp2_mixed', 'option_b_gain')
    mixed_b_loss = get_config_float('exp2_mixed', 'option_b_loss')

    # 组装21道题
    all_questions = []
    global_id = 1

    # 收益域（题1-7）
    for i, q in enumerate(gain_questions):
        all_questions.append({
            'id': global_id,
            'domain': 'gain',
            'domainIndex': i + 1,
            'isFirstOfDomain': (i == 0),
            'optionA': f'100%的概率获得{gain_a}元',
            'optionB': f'{int(q["prob_high"]*100)}%的概率获得{gain_b_high}元，{int(q["prob_low"]*100)}%的概率获得{gain_b_low}元',
            'optionAAmount': gain_a,
            'probHigh': q['prob_high'],
            'probLow': q['prob_low'],
        })
        global_id += 1

    # 损失域（题8-14）
    for i, q in enumerate(loss_questions):
        all_questions.append({
            'id': global_id,
            'domain': 'loss',
            'domainIndex': i + 1,
            'isFirstOfDomain': (i == 0),
            'optionA': f'100%的概率损失{loss_a}元',
            'optionB': f'{int(q["prob_high"]*100)}%的概率损失{loss_b_high}元，{int(q["prob_low"]*100)}%的概率损失{loss_b_low}元',
            'optionAAmount': loss_a,
            'probHigh': q['prob_high'],
            'probLow': q['prob_low'],
        })
        global_id += 1

    # 混合域（题15-21）
    for i, q in enumerate(mixed_questions):
        all_questions.append({
            'id': global_id,
            'domain': 'mixed',
            'domainIndex': i + 1,
            'isFirstOfDomain': (i == 0),
            'optionA': f'100%的概率获得{mixed_a}元',
            'optionB': f'{int(q["prob_gain"]*100)}%的概率获得{mixed_b_gain}元，{int(q["prob_loss"]*100)}%的概率损失{mixed_b_loss}元',
            'optionAAmount': mixed_a,
            'probGain': q['prob_gain'],
            'probLoss': q['prob_loss'],
        })
        global_id += 1

    return jsonify({
        'success': True,
        'questions': all_questions,
    })


@experiment_bp.route('/exp2/submit', methods=['POST'])
@login_required
def submit_exp2_answer():
    """提交实验2单题答案（三域结构）"""
    data = request.get_json()
    question_id = data.get('questionId')
    domain = data.get('domain', '')
    choice = data.get('choice')
    q_start_time = data.get('qStartTime')
    q_end_time = data.get('qEndTime')
    decision_time_ms = data.get('decisionTimeMs')

    if not all([question_id, choice, domain, q_start_time, q_end_time, decision_time_ms is not None]):
        return jsonify({'success': False, 'message': '参数不完整'}), 400

    existing = Exp2Answer.query.filter_by(
        subject_id=current_user.id, question_id=question_id
    ).first()
    if existing:
        return jsonify({'success': False, 'message': '该题已提交'}), 400

    answer = Exp2Answer(
        subject_id=current_user.id,
        question_id=question_id,
        domain=domain,
        choice=choice,
        q_start_time=q_start_time,
        q_end_time=q_end_time,
        decision_time_ms=decision_time_ms,
    )
    db.session.add(answer)

    progress = ExperimentProgress.query.filter_by(subject_id=current_user.id).first()
    if progress:
        progress.current_question_num = question_id

    db.session.commit()
    return jsonify({'success': True, 'questionId': question_id})


@experiment_bp.route('/exp2/result', methods=['GET'])
@login_required
def get_exp2_result():
    """获取实验2抽取结果（三域结构）"""
    progress = ExperimentProgress.query.filter_by(subject_id=current_user.id).first()
    if not progress:
        return jsonify({'success': False}), 404

    selected_q, payoff = lottery_exp2(current_user.id, progress.random_seed)

    answer = Exp2Answer.query.filter_by(
        subject_id=current_user.id, question_id=selected_q
    ).first()

    return jsonify({
        'success': True,
        'selectedQuestion': selected_q,
        'domain': answer.domain if answer else None,
        'choice': answer.choice if answer else None,
        'payoff': payoff,
    })


# ==================== 实验3 API ====================

@experiment_bp.route('/exp3/config', methods=['GET'])
@login_required
def get_exp3_config():
    """获取实验3配置"""
    round_configs = get_config_json('exp3_rounds', 'round_configs')
    progress = ExperimentProgress.query.filter_by(subject_id=current_user.id).first()

    return jsonify({
        'success': True,
        'roundConfigs': round_configs,
        'initialFund': get_config_float('exp3', 'initial_fund'),
        'fixedPrice': get_config_float('exp3', 'fixed_price'),
        'onDemandPrice': get_config_float('exp3', 'on_demand_price'),
        'subscriptionBasePrice': get_config_float('exp3', 'subscription_base_price'),
        'subscriptionExcessPrice': get_config_float('exp3', 'subscription_excess_price'),
        'demandLower': get_config_float('exp3', 'demand_lower'),
        'demandUpper': get_config_float('exp3', 'demand_upper'),
        'profitExchangeRate': get_config_float('exp3', 'profit_exchange_rate'),
        'randomSeed': progress.random_seed if progress else 0,
    })


@experiment_bp.route('/exp3/submit-round', methods=['POST'])
@login_required
def submit_exp3_round():
    """提交实验3单轮决策"""
    data = request.get_json()
    round_id = data.get('roundId')
    is_participate = data.get('isParticipate', True)
    purchase_mode = data.get('purchaseMode', 'fixed')
    purchase_quantity = data.get('purchaseQuantity', 0)
    q_start_time = data.get('qStartTime')
    q_end_time = data.get('qEndTime')
    decision_time_ms = data.get('decisionTimeMs')

    if round_id is None:
        return jsonify({'success': False, 'message': '参数不完整'}), 400

    # 检查重复提交
    existing = Exp3Round.query.filter_by(
        subject_id=current_user.id, round_id=round_id
    ).first()
    if existing:
        return jsonify({'success': False, 'message': '该轮已提交'}), 400

    progress = ExperimentProgress.query.filter_by(subject_id=current_user.id).first()
    round_configs = get_config_json('exp3_rounds', 'round_configs')
    round_config = next((r for r in round_configs if r['roundId'] == round_id), None)

    if not round_config:
        return jsonify({'success': False, 'message': '轮次配置不存在'}), 400

    # 生成真实需求
    real_demand = generate_real_demand(progress.random_seed, round_id)
    business_value = round_config['businessValue']
    demand_lower = get_config_float('exp3', 'demand_lower')
    demand_upper = get_config_float('exp3', 'demand_upper')

    # 计算利润
    fixed_price = get_config_float('exp3', 'fixed_price')
    on_demand_price = get_config_float('exp3', 'on_demand_price')
    sub_base = get_config_float('exp3', 'subscription_base_price')
    sub_excess = get_config_float('exp3', 'subscription_excess_price')

    # 第5轮为认真检测轮，利润设为0，不计入累计利润
    if round_id == 5:
        current_profit = 0.0
    else:
        current_profit = calculate_profit(
            business_value, real_demand, purchase_mode,
            purchase_quantity, is_participate,
            fixed_price, on_demand_price, sub_base, sub_excess
        )

    # 计算累计利润（排除第5轮认真检测轮）
    prev_rounds = Exp3Round.query.filter_by(subject_id=current_user.id).all()
    prev_total = sum(r.current_profit for r in prev_rounds if r.round_id != 5)
    cumulative = prev_total + current_profit

    exp3_round = Exp3Round(
        subject_id=current_user.id,
        round_id=round_id,
        business_value=business_value,
        demand_lower=demand_lower,
        demand_upper=demand_upper,
        real_demand=real_demand,
        is_participate=is_participate,
        purchase_mode=purchase_mode,
        purchase_quantity=purchase_quantity,
        current_profit=current_profit,
        decision_time_ms=decision_time_ms or 0,
        cumulative_profit=cumulative,
        q_start_time=q_start_time or 0,
        q_end_time=q_end_time or 0,
    )
    db.session.add(exp3_round)

    # 第5轮同时作为认真检测轮：检查订购量是否为99
    if round_id == 5:
        correct_answer = get_config_float('exp3', 'attention_check_answer')
        passed = abs(purchase_quantity - correct_answer) < 0.01
        # 删除旧的认真检测记录（如有）
        Exp3AttentionCheck.query.filter_by(subject_id=current_user.id).delete()
        check = Exp3AttentionCheck(
            subject_id=current_user.id,
            input_value=purchase_quantity,
            passed=passed,
            decision_time_ms=decision_time_ms or 0,
        )
        db.session.add(check)

    if progress:
        progress.current_question_num = round_id

    db.session.commit()

    return jsonify({
        'success': True,
        'roundId': round_id,
        'realDemand': real_demand,
        'businessValue': business_value,
        'purchaseMode': purchase_mode,
        'purchaseQuantity': purchase_quantity,
        'currentProfit': current_profit,
        'cumulativeProfit': cumulative,
    })


@experiment_bp.route('/exp3/attention-check', methods=['POST'])
@login_required
def submit_attention_check():
    """提交实验3认真测试"""
    data = request.get_json()
    input_value = data.get('inputValue', 0)
    decision_time_ms = data.get('decisionTimeMs', 0)

    correct_answer = get_config_float('exp3', 'attention_check_answer')
    passed = abs(input_value - correct_answer) < 0.01

    check = Exp3AttentionCheck(
        subject_id=current_user.id,
        input_value=input_value,
        passed=passed,
        decision_time_ms=decision_time_ms,
    )
    db.session.add(check)
    db.session.commit()

    return jsonify({'success': True, 'passed': passed})


@experiment_bp.route('/exp3/attention-check', methods=['GET'])
@login_required
def get_attention_check_status():
    """查询认真检测是否已完成"""
    check = Exp3AttentionCheck.query.filter_by(subject_id=current_user.id).first()
    return jsonify({
        'success': True,
        'done': check is not None,
        'passed': check.passed if check else None,
    })


@experiment_bp.route('/exp3/rounds', methods=['GET'])
@login_required
def get_exp3_rounds():
    """获取实验3已完成的轮次数据"""
    rounds = Exp3Round.query.filter_by(subject_id=current_user.id).order_by(Exp3Round.round_id).all()
    return jsonify({
        'success': True,
        'rounds': [r.to_dict() for r in rounds],
    })


# ==================== 结果查看 ====================

@experiment_bp.route('/final-result', methods=['GET'])
@login_required
def get_final_result():
    """获取最终实验结果"""
    result = ExperimentResult.query.filter_by(subject_id=current_user.id).first()
    if not result:
        return jsonify({'success': False, 'message': '实验尚未完成'}), 404

    base_reward = get_config_float('global', 'base_reward')
    rounds = Exp3Round.query.filter_by(subject_id=current_user.id).order_by(Exp3Round.round_id).all()

    return jsonify({
        'success': True,
        'result': result.to_dict(),
        'baseReward': base_reward,
        'exp3Rounds': [r.to_dict() for r in rounds],
    })
