from models import db
from datetime import datetime


class ExperimentProgress(db.Model):
    """实验进度表"""
    __tablename__ = 'experiment_progress'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False, unique=True)
    # 阶段: not_started, exp1_intro, exp1_test, exp1_running, exp1_result,
    #       exp2_intro, exp2_test, exp2_running, exp2_result,
    #       exp3_intro, exp3_test, exp3_running, exp3_result, completed
    current_stage = db.Column(db.String(32), default='not_started', nullable=False)
    current_question_num = db.Column(db.Integer, default=0, nullable=False)
    random_seed = db.Column(db.Integer, nullable=False)
    consent_agreed = db.Column(db.Boolean, default=False, nullable=False)
    start_time = db.Column(db.BigInteger, nullable=True)  # Unix timestamp ms
    end_time = db.Column(db.BigInteger, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'subjectId': self.subject_id,
            'currentStage': self.current_stage,
            'currentQuestionNum': self.current_question_num,
            'randomSeed': self.random_seed,
            'consentAgreed': self.consent_agreed,
            'startTime': self.start_time,
            'endTime': self.end_time,
        }


class Exp1Answer(db.Model):
    """实验1答案表"""
    __tablename__ = 'exp1_answers'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    question_id = db.Column(db.Integer, nullable=False)
    choice = db.Column(db.String(2), nullable=False)  # "A" or "B"
    q_start_time = db.Column(db.BigInteger, nullable=False)  # Unix timestamp ms
    q_end_time = db.Column(db.BigInteger, nullable=False)
    decision_time_ms = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'subjectId': self.subject_id,
            'questionId': self.question_id,
            'choice': self.choice,
            'qStartTime': self.q_start_time,
            'qEndTime': self.q_end_time,
            'decisionTimeMs': self.decision_time_ms,
        }


class Exp2Answer(db.Model):
    """实验2答案表"""
    __tablename__ = 'exp2_answers'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    question_id = db.Column(db.Integer, nullable=False)
    domain = db.Column(db.String(16), nullable=False)  # "gain", "loss", "mixed"
    choice = db.Column(db.String(2), nullable=False)
    q_start_time = db.Column(db.BigInteger, nullable=False)
    q_end_time = db.Column(db.BigInteger, nullable=False)
    decision_time_ms = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'subjectId': self.subject_id,
            'questionId': self.question_id,
            'domain': self.domain,
            'choice': self.choice,
            'qStartTime': self.q_start_time,
            'qEndTime': self.q_end_time,
            'decisionTimeMs': self.decision_time_ms,
        }


class Exp3Round(db.Model):
    """实验3轮次表"""
    __tablename__ = 'exp3_rounds'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    round_id = db.Column(db.Integer, nullable=False)  # 1-7（第5轮为认真检测伪装轮）
    business_value = db.Column(db.Float, nullable=False)
    demand_lower = db.Column(db.Float, nullable=False)
    demand_upper = db.Column(db.Float, nullable=False)
    real_demand = db.Column(db.Float, nullable=False)
    is_participate = db.Column(db.Boolean, nullable=False)
    purchase_mode = db.Column(db.String(32), nullable=False)  # "fixed", "on_demand", "subscription"
    purchase_quantity = db.Column(db.Float, nullable=False)
    current_profit = db.Column(db.Float, nullable=False)
    decision_time_ms = db.Column(db.Integer, nullable=False)
    cumulative_profit = db.Column(db.Float, nullable=False)
    q_start_time = db.Column(db.BigInteger, nullable=False)
    q_end_time = db.Column(db.BigInteger, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'subjectId': self.subject_id,
            'roundId': self.round_id,
            'businessValue': self.business_value,
            'demandLower': self.demand_lower,
            'demandUpper': self.demand_upper,
            'realDemand': self.real_demand,
            'isParticipate': self.is_participate,
            'purchaseMode': self.purchase_mode,
            'purchaseQuantity': self.purchase_quantity,
            'currentProfit': self.current_profit,
            'decisionTimeMs': self.decision_time_ms,
            'cumulativeProfit': self.cumulative_profit,
            'qStartTime': self.q_start_time,
            'qEndTime': self.q_end_time,
        }


class Exp3AttentionCheck(db.Model):
    """实验3认真测试记录"""
    __tablename__ = 'exp3_attention_check'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    input_value = db.Column(db.Float, nullable=False)
    passed = db.Column(db.Boolean, nullable=False)
    decision_time_ms = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class ExperimentResult(db.Model):
    """实验结果汇总表"""
    __tablename__ = 'experiment_results'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False, unique=True)
    exp1_selected_q = db.Column(db.Integer, nullable=True)
    exp1_payoff = db.Column(db.Float, nullable=True)
    exp2_selected_q = db.Column(db.Integer, nullable=True)
    exp2_payoff = db.Column(db.Float, nullable=True)
    exp3_selected_round = db.Column(db.Integer, nullable=True)
    exp3_payoff = db.Column(db.Float, nullable=True)
    final_total_payment = db.Column(db.Float, nullable=True)
    exp1_validity = db.Column(db.Boolean, nullable=True)
    exp2_validity = db.Column(db.Boolean, nullable=True)
    exp3_validity = db.Column(db.Boolean, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'subjectId': self.subject_id,
            'exp1SelectedQ': self.exp1_selected_q,
            'exp1Payoff': self.exp1_payoff,
            'exp2SelectedQ': self.exp2_selected_q,
            'exp2Payoff': self.exp2_payoff,
            'exp3SelectedRound': self.exp3_selected_round,
            'exp3Payoff': self.exp3_payoff,
            'finalTotalPayment': self.final_total_payment,
            'exp1Validity': self.exp1_validity,
            'exp2Validity': self.exp2_validity,
            'exp3Validity': self.exp3_validity,
        }
