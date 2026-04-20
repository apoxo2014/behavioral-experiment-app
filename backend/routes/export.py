"""
数据导出路由 - Excel导出（4个Sheet）
"""
import io
from datetime import datetime, timezone, timedelta
from functools import wraps
from flask import Blueprint, send_file, jsonify
from flask_login import login_required, current_user
import pandas as pd
from models.user import Subject
from models.experiment import (ExperimentProgress, Exp1Answer, Exp2Answer,
                                Exp3Round, Exp3AttentionCheck, ExperimentResult)
from services.config_service import get_config_float, get_config_json
from services.experiment_engine import check_exp1_validity, check_exp2_validity, check_exp3_validity

export_bp = Blueprint('export', __name__)


def admin_required(f):
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if current_user.role != 'admin':
            return jsonify({'success': False, 'message': '无管理员权限'}), 403
        return f(*args, **kwargs)
    return decorated


def _ms_to_datetime(ms_timestamp):
    """将毫秒时间戳转换为 YYYY-MM-DD HH:MM:SS 格式字符串"""
    if ms_timestamp is None:
        return None
    try:
        dt = datetime.fromtimestamp(ms_timestamp / 1000, tz=timezone(timedelta(hours=8)))
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except (ValueError, OSError, TypeError):
        return None


def _ms_to_seconds(ms_value):
    """将毫秒转换为秒（保留2位小数）"""
    if ms_value is None:
        return None
    try:
        return round(ms_value / 1000, 2)
    except (TypeError, ValueError):
        return None


@export_bp.route('/excel', methods=['GET'])
@admin_required
def export_excel():
    """导出完整实验数据Excel（4个Sheet）"""
    output = io.BytesIO()

    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Sheet1: 被试总表
        _write_summary_sheet(writer)
        # Sheet2: 实验1明细
        _write_exp1_sheet(writer)
        # Sheet3: 实验2明细
        _write_exp2_sheet(writer)
        # Sheet4: 实验3明细
        _write_exp3_sheet(writer)

    output.seek(0)
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name='experiment_data.xlsx'
    )


def _write_summary_sheet(writer):
    """Sheet1: 被试总表"""
    subjects = Subject.query.filter_by(role='subject').order_by(Subject.id).all()
    rows = []
    for s in subjects:
        progress = ExperimentProgress.query.filter_by(subject_id=s.id).first()
        result = ExperimentResult.query.filter_by(subject_id=s.id).first()

        total_duration_s = None
        if progress and progress.start_time and progress.end_time:
            total_duration_s = _ms_to_seconds(progress.end_time - progress.start_time)

        row = {
            'User_ID': s.username,
            'Real_Name': s.real_name or '',
            'Status': progress.current_stage if progress else 'N/A',
            'Start_Time': _ms_to_datetime(progress.start_time) if progress else None,
            'End_Time': _ms_to_datetime(progress.end_time) if progress else None,
            'Total_Duration_s': total_duration_s,
            'Random_Seed': progress.random_seed if progress else None,
            'Exp1_Selected_Q': result.exp1_selected_q if result else None,
            'Exp1_Payoff': result.exp1_payoff if result else None,
            'Exp1_Validity': result.exp1_validity if result else None,
            'Exp2_Selected_Q': result.exp2_selected_q if result else None,
            'Exp2_Payoff': result.exp2_payoff if result else None,
            'Exp2_Validity': result.exp2_validity if result else None,
            'Exp3_Payoff': result.exp3_payoff if result else None,
            'Exp3_Validity': result.exp3_validity if result else None,
            'Final_Total_Payment': result.final_total_payment if result else None,
        }
        rows.append(row)

    df = pd.DataFrame(rows)
    df.to_excel(writer, sheet_name='被试总表', index=False)


def _write_exp1_sheet(writer):
    """Sheet2: 实验1明细表"""
    answers = Exp1Answer.query.order_by(Exp1Answer.subject_id, Exp1Answer.question_id).all()
    rows = []

    # 预加载所有被试信息
    subject_map = {s.id: s.username for s in Subject.query.filter_by(role='subject').all()}

    # 计算切换点
    subject_answers = {}
    for a in answers:
        if a.subject_id not in subject_answers:
            subject_answers[a.subject_id] = []
        subject_answers[a.subject_id].append(a)

    for a in answers:
        # 判断切换点：该题是否是从A切换到B的第一题
        switch_flag = False
        sa = subject_answers.get(a.subject_id, [])
        sa.sort(key=lambda x: x.question_id)
        for i, ans in enumerate(sa):
            if ans.question_id == a.question_id:
                if ans.choice == 'B' and i > 0 and sa[i-1].choice == 'A':
                    switch_flag = True
                break

        row = {
            'User_ID': subject_map.get(a.subject_id, ''),
            'Question_ID': a.question_id,
            'Choice': a.choice,
            'Q_Start_Time': _ms_to_datetime(a.q_start_time),
            'Q_End_Time': _ms_to_datetime(a.q_end_time),
            'Decision_Time_s': _ms_to_seconds(a.decision_time_ms),
            'Switch_Point_Flag': 1 if switch_flag else 0,
            'Validity_Flag': 1 if check_exp1_validity(a.subject_id) else 0,
        }
        rows.append(row)

    df = pd.DataFrame(rows)
    df.to_excel(writer, sheet_name='实验1明细', index=False)


def _write_exp2_sheet(writer):
    """Sheet3: 实验2明细表（三域结构，分域检测切换点）"""
    answers = Exp2Answer.query.order_by(Exp2Answer.subject_id, Exp2Answer.question_id).all()
    rows = []
    subject_map = {s.id: s.username for s in Subject.query.filter_by(role='subject').all()}

    # 按被试+域分组计算切换点
    subject_domain_answers = {}  # {(subject_id, domain): [answers]}
    for a in answers:
        key = (a.subject_id, a.domain)
        if key not in subject_domain_answers:
            subject_domain_answers[key] = []
        subject_domain_answers[key].append(a)

    domain_label = {'gain': '收益域', 'loss': '损失域', 'mixed': '混合域'}

    for a in answers:
        # 分域检测切换点
        switch_flag = False
        key = (a.subject_id, a.domain)
        sa = subject_domain_answers.get(key, [])
        sa.sort(key=lambda x: x.question_id)
        for i, ans in enumerate(sa):
            if ans.question_id == a.question_id:
                if ans.choice == 'B' and i > 0 and sa[i-1].choice == 'A':
                    switch_flag = True
                break

        row = {
            'User_ID': subject_map.get(a.subject_id, ''),
            'Question_ID': a.question_id,
            'Domain': domain_label.get(a.domain, a.domain),
            'Choice': a.choice,
            'Q_Start_Time': _ms_to_datetime(a.q_start_time),
            'Q_End_Time': _ms_to_datetime(a.q_end_time),
            'Decision_Time_s': _ms_to_seconds(a.decision_time_ms),
            'Switch_Point_Flag': 1 if switch_flag else 0,
            'Validity_Flag': 1 if check_exp2_validity(a.subject_id) else 0,
        }
        rows.append(row)

    df = pd.DataFrame(rows)
    df.to_excel(writer, sheet_name='实验2明细', index=False)


def _write_exp3_sheet(writer):
    """Sheet4: 实验3明细表"""
    rounds = Exp3Round.query.order_by(Exp3Round.subject_id, Exp3Round.round_id).all()
    rows = []
    subject_map = {s.id: s.username for s in Subject.query.filter_by(role='subject').all()}

    for r in rounds:
        # 认真检测轮为round_id=5
        is_attention = 1 if r.round_id == 5 else 0
        # 显示期数：round 1-4显示第1-4期，round 5为认真检测，round 6显示第5期，round 7显示第6期
        if r.round_id <= 4:
            display_period = r.round_id
        elif r.round_id == 5:
            display_period = '认真检测'
        elif r.round_id == 6:
            display_period = 5
        else:
            display_period = 6
        row = {
            'User_ID': subject_map.get(r.subject_id, ''),
            'Round_ID': r.round_id,
            'Display_Period': display_period,
            'Is_Attention_Check': is_attention,
            'Business_Value': r.business_value,
            'Demand_Lower': r.demand_lower,
            'Demand_Upper': r.demand_upper,
            'Real_Demand': r.real_demand,
            'Is_Participate': 1 if r.is_participate else 0,
            'Purchase_Mode': r.purchase_mode,
            'Purchase_Quantity': r.purchase_quantity,
            'Current_Profit': r.current_profit,
            'Decision_Time_s': _ms_to_seconds(r.decision_time_ms),
            'Cumulative_Profit': r.cumulative_profit,
            'Q_Start_Time': _ms_to_datetime(r.q_start_time),
            'Q_End_Time': _ms_to_datetime(r.q_end_time),
            'Validity_Flag': 1 if check_exp3_validity(r.subject_id) else 0,
        }
        rows.append(row)

    df = pd.DataFrame(rows)
    df.to_excel(writer, sheet_name='实验3明细', index=False)
