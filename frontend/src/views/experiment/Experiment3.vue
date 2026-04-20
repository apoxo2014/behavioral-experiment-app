<template>
  <div class="page-container">
    <!-- 介绍 -->
    <div v-if="phase === 'intro'" class="elegant-card">
      <h2 class="page-title">实验3任务描述</h2>
      <div class="intro-content">
        <p>接下来，您将进行一项决策任务。在本任务中，您将担任一家企业的数据采购负责人。</p>
        <p>公司本季度的采购预算为<strong style="color: var(--danger-color);">500万元（虚拟币）</strong>。在每一轮决策中，数据卖家将通过交易平台公布当期的数据交易价格。您的目标是根据当期业务需求情况，决定是否参与本轮数据交易。若不参与采购，会对企业业务造成损失；若选择参与，您还需要进一步决定数据的采购方式和采购规模。在您作出决策后，系统将生成当期的实际需求，并进行记录。最终实验结束后向您反馈每一轮的收益结果。您的个人真实奖金，将与您为企业创造的最终利润按比例挂钩。</p>
        <p>在本实验中，数据交易可能采用以下方式之一：</p>
        <ul>
          <li><strong>固定订阅：</strong>根据订购规模范围支付固定费用，超出调用次数则无法继续使用。</li>
          <li><strong>按需计费：</strong>每次调用前支付调用一次的费用。</li>
          <li><strong>订阅（允许超额）：</strong>在固定订阅基础上，超出订购规模的部分按超额单价计费。</li>
        </ul>
        <p>本实验将进行六期决策，每一期决策相互独立。</p>
        <p>请您根据当前页面所提供的信息，完成理解测试，通过后即可进入正式决策任务，请认真完成每一轮决策。</p>
      </div>
      <div style="text-align: center; margin-top: 32px;">
        <el-button type="primary" size="large" @click="startTest" round style="min-width: 180px;">进入理解测试</el-button>
      </div>
    </div>

    <!-- 理解测试 -->
    <div v-else-if="phase === 'test'" class="elegant-card">
      <h2 class="page-title">理解测试</h2>
      <div class="test-questions">
        <div class="test-q" :class="{ 'q-wrong': testChecked && testAnswers.q1 !== 'B' }">
          <p><strong>1. 在本实验中，您的角色是？</strong></p>
          <el-radio-group v-model="testAnswers.q1">
            <el-radio value="A">A. 数据卖家，负责制定价格</el-radio>
            <el-radio value="B">B. 数据采购方，负责决定是否购买以及如何购买</el-radio>
            <el-radio value="C">C. 数据交易平台，负责撮合并制定价格</el-radio>
            <el-radio value="D">D. 市场监管方</el-radio>
          </el-radio-group>
          <div v-if="testChecked && testAnswers.q1 !== 'B'" class="correct-hint">
            <span class="correct-icon">✓</span> 正确答案：B. 数据采购方，负责决定是否购买以及如何购买
          </div>
        </div>
        <div class="test-q" :class="{ 'q-wrong': testChecked && testAnswers.q2 !== 'B' }">
          <p><strong>2. 在每一轮中，数据的交易价格是如何确定的？</strong></p>
          <el-radio-group v-model="testAnswers.q2">
            <el-radio value="A">A. 由我在决策时自行设定</el-radio>
            <el-radio value="B">B. 由数据卖家事先设定并公布</el-radio>
            <el-radio value="C">C. 由平台根据供需自动调整</el-radio>
            <el-radio value="D">D. 随机生成</el-radio>
          </el-radio-group>
          <div v-if="testChecked && testAnswers.q2 !== 'B'" class="correct-hint">
            <span class="correct-icon">✓</span> 正确答案：B. 由数据卖家事先设定并公布
          </div>
        </div>
        <div class="test-q" :class="{ 'q-wrong': testChecked && testAnswers.q3 !== 'B' }">
          <p><strong>3. 如果您在某一轮选择“不参与交易”，将会发生什么？</strong></p>
          <el-radio-group v-model="testAnswers.q3">
            <el-radio value="A">A. 可以免费使用数据</el-radio>
            <el-radio value="B">B. 本轮不使用数据，并产生业务影响（或机会损失）</el-radio>
            <el-radio value="C">C. 自动进入下一轮且收益不变</el-radio>
            <el-radio value="D">D. 系统会帮您随机下单</el-radio>
          </el-radio-group>
          <div v-if="testChecked && testAnswers.q3 !== 'B'" class="correct-hint">
            <span class="correct-icon">✓</span> 正确答案：B. 本轮不使用数据，并产生业务影响（或机会损失）
          </div>
        </div>
        <div class="test-q" :class="{ 'q-wrong': testChecked && testAnswers.q4 !== 'C' }">
          <p><strong>4. 关于每一轮的数据使用需求，以下哪一项是正确的？</strong></p>
          <el-radio-group v-model="testAnswers.q4">
            <el-radio value="A">A. 需求在决策前是完全确定的</el-radio>
            <el-radio value="B">B. 需求由我自行决定</el-radio>
            <el-radio value="C">C. 需求在一个预测区间内随机产生</el-radio>
            <el-radio value="D">D. 需求在每一轮都相同</el-radio>
          </el-radio-group>
          <div v-if="testChecked && testAnswers.q4 !== 'C'" class="correct-hint">
            <span class="correct-icon">✓</span> 正确答案：C. 需求在一个预测区间内随机产生
          </div>
        </div>
        <div class="test-q" :class="{ 'q-wrong': testChecked && testAnswers.q5 !== 'B' }">
          <p><strong>5. 以下哪一项正确描述了“固定订阅”和“订阅（允许超额）”的区别？</strong></p>
          <el-radio-group v-model="testAnswers.q5">
            <el-radio value="A">A. 订阅（允许超额）一定比固定订阅便宜</el-radio>
            <el-radio value="B">B. 固定订阅在使用量超过订购规模时无法继续使用数据，而订阅（允许超额）可以继续使用并对超出部分额外付费</el-radio>
            <el-radio value="C">C. 固定订阅需要事先确定采购规模，按需计费按实际使用付费</el-radio>
            <el-radio value="D">D. 两者没有本质区别</el-radio>
          </el-radio-group>
          <div v-if="testChecked && testAnswers.q5 !== 'B'" class="correct-hint">
            <span class="correct-icon">✓</span> 正确答案：B. 固定订阅在使用量超过订购规模时无法继续使用数据，而订阅（允许超额）可以继续使用并对超出部分额外付费
          </div>
        </div>
      </div>
      <div v-if="testError" style="color: var(--danger-color); text-align: center; margin-top: 16px;">{{ testError }}</div>
      <div style="display: flex; justify-content: center; gap: 16px; margin-top: 32px;">
        <el-button size="large" @click="backToIntro" round style="min-width: 140px;">任务说明</el-button>
        <el-button type="primary" size="large" @click="checkTest" round style="min-width: 140px;">{{ testChecked ? '重新提交' : '提交' }}</el-button>
      </div>
    </div>

    <!-- 正式实验 -->
    <div v-else-if="phase === 'running'" class="elegant-card">
      <!-- 正式轮次 -->
      <div>
        <h2 class="page-title" style="text-align: center;">第{{ displayPeriod }}期</h2>

        <!-- 企业情况 -->
        <div class="section-block">
          <h3 class="section-title">企业情况</h3>
          <p v-if="currentRoundConfig" class="section-text">
            当期企业业务价值为<strong :class="valueLevelClass">{{ currentRoundConfig.label }}</strong>，单价为{{ currentRoundConfig.businessValue }}万元/万次，需求预测区间为[{{ config.demandLower }}, {{ config.demandUpper }}]万次。
          </p>
        </div>

        <!-- 卖家情况 -->
        <div class="section-block">
          <h3 class="section-title">卖家情况</h3>
          <p class="section-text">当期数据采购规则：</p>
          <ul class="seller-rules">
            <li>固定订阅：{{ config.fixedPrice }}万元/万次</li>
            <li>按需计费：{{ config.onDemandPrice }}万元/万次</li>
            <li>订阅（允许超额）：{{ config.subscriptionBasePrice }}万元/万次，超额单价{{ config.subscriptionExcessPrice }}万元/万次</li>
          </ul>
        </div>

        <!-- 认真检测提示（仅round_id=5即认真检测轮显示） -->
        <div v-if="currentRound === 5" class="attention-check-box">
          <p>为了验证系统数据接口是否正常接收您的指令，本轮请不要进行任何采购计算，请直接在订购量输入框内填写数字99。</p>
        </div>

        <!-- 您的决策 -->
        <div class="section-block">
          <h3 class="section-title">您的决策</h3>
          <p class="section-text">您的机制选择是：</p>
          <ul class="decision-options">
            <li>固定订阅</li>
            <li>按需计费</li>
            <li>订阅（允许超额）</li>
          </ul>
          <el-radio-group v-model="decision.purchaseMode" size="large" style="margin-bottom: 20px;">
            <el-radio-button value="fixed">固定订阅</el-radio-button>
            <el-radio-button value="on_demand">按需计费</el-radio-button>
            <el-radio-button value="subscription">订阅（允许超额）</el-radio-button>
          </el-radio-group>

          <div class="quantity-input-row">
            <span>您的订购量是：</span>
            <el-input-number v-model="decision.purchaseQuantity" :min="0" :max="999" :step="1" size="large" style="width: 150px;" />
            <span>万次</span>
          </div>
        </div>

        <div style="text-align: center; margin-top: 32px;">
          <el-button type="primary" size="large" :loading="submitting" @click="submitRound" round style="min-width: 180px;">
            确定下单
          </el-button>
        </div>
      </div>
    </div>

    <!-- 结果弹窗 -->
    <el-dialog v-model="showResultDialog" title="本轮结果" width="480px" :close-on-click-modal="false" center>
      <div v-if="roundResult" style="text-align: center;">
        <div class="info-grid" style="margin-bottom: 20px;">
          <div class="info-item">
            <span class="info-label">真实需求</span>
            <span class="info-value">{{ roundResult.realDemand }} 万次</span>
          </div>
          <div class="info-item">
            <span class="info-label">采购模式</span>
            <span class="info-value">{{ modeLabel(roundResult.purchaseMode) }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">采购量</span>
            <span class="info-value">{{ roundResult.purchaseQuantity }} 万次</span>
          </div>
        </div>
        <p style="color: #64748b;">本轮利润</p>
        <div class="result-modal-value" :class="{ positive: roundResult.currentProfit >= 0, negative: roundResult.currentProfit < 0 }">
          {{ roundResult.currentProfit >= 0 ? '+' : '' }}{{ roundResult.currentProfit.toFixed(2) }} 万元
        </div>
        <p style="color: #94a3b8; font-size: 13px;">累计利润：{{ roundResult.cumulativeProfit.toFixed(2) }} 万元</p>
      </div>
      <template #footer>
        <el-button type="primary" @click="nextRound" round>继续</el-button>
      </template>
    </el-dialog>

    <!-- 实验3结果 -->
    <div v-if="phase === 'result'" class="elegant-card">
      <h2 class="page-title" style="text-align: center;">游戏结束</h2>

      <div class="result-summary">
        <h3 class="summary-subtitle">以下是您实验3中每轮的决策结果：</h3>

        <table class="rounds-table">
          <thead>
            <tr>
              <th>下单次数</th>
              <th>采购模式</th>
              <th>采购量</th>
              <th>企业需求</th>
              <th>当期利润</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(r, idx) in realRoundsData" :key="r.roundId">
              <td>{{ idx + 1 }}</td>
              <td>{{ modeLabel(r.purchaseMode) }}</td>
              <td>{{ r.purchaseQuantity }}</td>
              <td>{{ r.realDemand }}</td>
              <td :class="{ 'profit-positive': r.currentProfit >= 0, 'profit-negative': r.currentProfit < 0 }">
                {{ r.currentProfit.toFixed(2) }}
              </td>
            </tr>
          </tbody>
        </table>

        <p class="total-profit-line">
          实验3累计总利润：<strong class="red-text">{{ cumulativeProfit.toFixed(2) }} 万元</strong>
        </p>

        <p class="payoff-explain">
          感谢您的参与！系统已按照该实验总利润折算您本轮的收益，您在实验3中的收益为：<strong class="red-text">{{ exp3PayoffDisplay }} 元</strong>。
        </p>

        <p class="final-feedback">
          您最终的反馈金额为：<strong class="red-text">{{ finalPaymentDisplay }} 元</strong>（以"查看最终结果"为准）
        </p>
      </div>

      <div style="display: flex; justify-content: center; gap: 16px; margin-top: 32px; padding-top: 24px; border-top: 1px solid #e2e8f0;">
        <el-button size="large" @click="router.push('/')" round style="min-width: 140px;">首页</el-button>
        <el-button type="primary" size="large" @click="finishAll" round style="min-width: 140px;">查看最终结果</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useExperimentStore } from '@/stores/experiment'
import { ElMessage } from 'element-plus'
import api from '@/api'

const router = useRouter()
const expStore = useExperimentStore()

const phase = ref('intro')
const config = reactive({
  roundConfigs: [], fixedPrice: 2.3, onDemandPrice: 3.4,
  subscriptionBasePrice: 2.7, subscriptionExcessPrice: 4.1,
  demandLower: 10, demandUpper: 50, initialFund: 500,
  profitExchangeRate: 85,
})
const roundsData = ref([])
const exp3PayoffDisplay = ref('0.00')
const finalPaymentDisplay = ref('0.00')
const currentRound = ref(1)
const cumulativeProfit = ref(0)
const submitting = ref(false)
const showResultDialog = ref(false)
const roundResult = ref(null)
let qStartTime = 0

const testAnswers = reactive({ q1: '', q2: '', q3: '', q4: '', q5: '' })
const testError = ref('')
const testChecked = ref(false)

const decision = reactive({
  isParticipate: true,
  purchaseMode: 'fixed',
  purchaseQuantity: 25,
})

const currentRoundConfig = computed(() => config.roundConfigs.find(r => r.roundId === currentRound.value))

// 显示期数：round 1-4显示1-4，round 5（认真检测）显示5，round 6（真实第5期）显示5，round 7显示6
const displayPeriod = computed(() => {
  const r = currentRound.value
  if (r <= 4) return r
  if (r === 5) return 5  // 认真检测轮伪装为第5期
  if (r === 6) return 5  // 真实第5期
  return 6              // round 7 → 第6期
})

// 结算页面只显示真实轮次（排除round_id=5认真检测轮）
const realRoundsData = computed(() => roundsData.value.filter(r => r.roundId !== 5))

const valueLevelClass = computed(() => {
  if (!currentRoundConfig.value) return ''
  const level = currentRoundConfig.value.valueLevel
  if (level === 'high') return 'value-high'
  if (level === 'low') return 'value-low'
  return 'value-medium'
})

function modeLabel(mode) {
  const map = { fixed: '固定订阅', on_demand: '按需计费', subscription: '订阅（允许超额）' }
  return map[mode] || mode
}

async function loadConfig() {
  const res = await api.get('/experiment/exp3/config')
  if (res.success) {
    Object.assign(config, res)
  }
}

async function initPhase() {
  await expStore.fetchProgress()
  const stage = expStore.progress?.currentStage
  if (stage === 'exp3_intro') phase.value = 'intro'
  else if (stage === 'exp3_test') phase.value = 'test'
  else if (stage === 'exp3_running') {
    phase.value = 'running'
    // 恢复进度
    const res = await api.get('/experiment/exp3/rounds')
    if (res.success && res.rounds.length > 0) {
      const lastRound = res.rounds[res.rounds.length - 1]
      cumulativeProfit.value = lastRound.cumulativeProfit
      currentRound.value = lastRound.roundId + 1
    } else {
      currentRound.value = 1
    }
    if (currentRound.value > 7) {
      await expStore.advanceStage('exp3_result')
      phase.value = 'result'
    } else {
      qStartTime = Date.now()
    }
  }
  else if (stage === 'exp3_result') {
    phase.value = 'result'
    await loadResultData()
  }
  else router.push('/')
}



function backToIntro() {
  phase.value = 'intro'
}

async function startTest() {
  await expStore.advanceStage('exp3_test')
  phase.value = 'test'
}

function checkTest() {
  // 正确答案：q1=B, q2=B, q3=B, q4=C, q5=B
  if (testAnswers.q1 !== 'B' || testAnswers.q2 !== 'B' || testAnswers.q3 !== 'B' || testAnswers.q4 !== 'C' || testAnswers.q5 !== 'B') {
    testChecked.value = true
    testError.value = '部分答案不正确，请查看正确答案后重新作答'
    return
  }
  testError.value = ''
  testChecked.value = false
  startExperiment()
}

async function startExperiment() {
  await expStore.advanceStage('exp3_running')
  phase.value = 'running'
  currentRound.value = 1
  qStartTime = Date.now()
}

async function submitRound() {
  submitting.value = true
  const now = Date.now()
  try {
    const payload = {
      roundId: currentRound.value,
      isParticipate: true,
      purchaseMode: decision.purchaseMode,
      purchaseQuantity: decision.purchaseQuantity,
      qStartTime: qStartTime,
      qEndTime: now,
      decisionTimeMs: now - qStartTime,
    }
    const res = await api.post('/experiment/exp3/submit-round', payload)
    if (res.success) {
      roundResult.value = res
      cumulativeProfit.value = res.cumulativeProfit
      showResultDialog.value = true
    }
  } catch (err) {
    ElMessage.error(err?.message || '提交失败')
  } finally {
    submitting.value = false
  }
}



function nextRound() {
  showResultDialog.value = false

  if (currentRound.value >= 7) {
    // 所有7轮完成
    finishExp3()
    return
  }

  currentRound.value++
  decision.purchaseMode = 'fixed'
  decision.purchaseQuantity = 25
  qStartTime = Date.now()
}

async function finishExp3() {
  await expStore.advanceStage('exp3_result')
  phase.value = 'result'
  await loadResultData()
}

async function loadResultData() {
  // 加载每轮数据
  const roundsRes = await api.get('/experiment/exp3/rounds')
  if (roundsRes.success && roundsRes.rounds.length > 0) {
    roundsData.value = roundsRes.rounds
    // 累计利润排除认真检测轮(round_id=5)
    const realRounds = roundsRes.rounds.filter(r => r.roundId !== 5)
    cumulativeProfit.value = realRounds.reduce((sum, r) => sum + r.currentProfit, 0)
  }
  // 计算折算收益
  const exchangeRate = config.profitExchangeRate || 85
  const exp3Payoff = exchangeRate > 0 ? (cumulativeProfit.value / exchangeRate) : 0
  exp3PayoffDisplay.value = exp3Payoff.toFixed(2)

  // 获取实验1和实验2的收益
  let exp1Payoff = 0
  let exp2Payoff = 0
  const baseReward = 10 // 基础报酬10元
  try {
    const exp1Res = await api.get('/experiment/exp1/result')
    if (exp1Res.success) exp1Payoff = exp1Res.payoff || 0
  } catch { /* ignore */ }
  try {
    const exp2Res = await api.get('/experiment/exp2/result')
    if (exp2Res.success) exp2Payoff = exp2Res.payoff || 0
  } catch { /* ignore */ }

  // 先尝试获取后端已结算的最终结果
  try {
    const finalRes = await api.get('/experiment/final-result')
    if (finalRes.success && finalRes.result) {
      finalPaymentDisplay.value = (finalRes.result.finalTotalPayment || 0).toFixed(2)
      exp3PayoffDisplay.value = (finalRes.result.exp3Payoff || exp3Payoff).toFixed(2)
      return
    }
  } catch { /* 尚未结算，使用前端计算 */ }

  // 后端尚未结算时，前端自行计算总金额
  let total = baseReward + exp1Payoff + exp2Payoff + parseFloat(exp3PayoffDisplay.value)
  if (total < baseReward) total = baseReward // 最低保障
  finalPaymentDisplay.value = total.toFixed(2)
}

async function finishAll() {
  await expStore.advanceStage('completed')
  router.push('/result')
}

onMounted(async () => { await loadConfig(); await initPhase() })
</script>

<style scoped>
.exp-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.fund-display { font-size: 14px; color: var(--text-secondary); }
.fund-display .positive { color: var(--success-color); }
.fund-display .negative { color: var(--danger-color); }

.intro-content { line-height: 1.8; color: #475569; font-size: 15px; }
.intro-content p { margin: 12px 0; }
.intro-content ul { padding-left: 20px; margin: 8px 0; list-style: disc; }
.intro-content li { margin: 6px 0; }

.mode-cards { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 12px; margin: 20px 0; }
.mode-card { padding: 16px; border-radius: 10px; border: 1px solid #e2e8f0; background: #f8fafc; }
.mode-card h4 { font-size: 14px; color: #1e293b; margin-bottom: 8px; }
.mode-card p { font-size: 13px; color: #64748b; margin: 4px 0; }
.mode-card .price { color: var(--primary-color); font-weight: 500; margin-top: 8px; }

.round-info { margin-bottom: 24px; }
.info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.info-item { padding: 12px 16px; background: #f8fafc; border-radius: 8px; border: 1px solid #e2e8f0; }
.info-label { display: block; font-size: 12px; color: #94a3b8; margin-bottom: 4px; }
.info-value { font-size: 15px; font-weight: 600; color: #1e293b; }

.decision-area { display: flex; flex-direction: column; gap: 24px; }
.decision-step h4 { font-size: 15px; font-weight: 600; color: #334155; margin-bottom: 12px; }

.test-questions { display: flex; flex-direction: column; gap: 24px; }
.test-q p { margin-bottom: 12px; color: #334155; }
.test-q :deep(.el-radio-group) {
  display: flex !important;
  flex-direction: column !important;
  align-items: flex-start !important;
  gap: 4px !important;
  padding-left: 16px;
  width: 100%;
}

.test-q :deep(.el-radio) {
  display: flex;
  align-items: flex-start;
  height: auto;
  white-space: normal;
  margin-right: 0;
  padding: 10px 14px;
  border-radius: 6px;
  transition: background 0.2s;
  width: 100%;
  box-sizing: border-box;
}

.test-q :deep(.el-radio:hover) {
  background: #f8fafc;
}

.test-q :deep(.el-radio__input) {
  margin-top: 2px;
  flex-shrink: 0;
}

.test-q :deep(.el-radio__label) {
  white-space: normal;
  line-height: 1.6;
  font-size: 14px;
  color: #334155;
  padding-left: 8px;
  word-break: break-word;
}

.q-wrong {
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: 8px;
  padding: 16px;
}

.correct-hint {
  margin-top: 12px;
  padding: 10px 16px;
  background: #f0fdf4;
  border: 1px solid #bbf7d0;
  border-radius: 6px;
  color: #166534;
  font-size: 14px;
  font-weight: 500;
}

.correct-icon {
  display: inline-block;
  width: 20px;
  height: 20px;
  line-height: 20px;
  text-align: center;
  background: #22c55e;
  color: white;
  border-radius: 50%;
  font-size: 12px;
  margin-right: 6px;
}

/* 决策界面样式 */
.section-block {
  margin-bottom: 24px;
}
.section-title {
  font-size: 18px;
  font-weight: 700;
  color: #1e293b;
  margin-bottom: 12px;
}
.section-text {
  font-size: 15px;
  color: #334155;
  line-height: 1.8;
  margin-bottom: 8px;
}
.seller-rules, .decision-options {
  list-style: disc;
  padding-left: 24px;
  margin: 8px 0 16px;
  font-size: 15px;
  color: #334155;
  line-height: 2;
}
.value-high {
  color: #dc2626;
  font-weight: 700;
}
.value-low {
  color: #16a34a;
  font-weight: 700;
}
.value-medium {
  color: #d97706;
  font-weight: 700;
}
.attention-check-box {
  border: 2px solid #dc2626;
  padding: 16px 20px;
  margin: 16px 0 24px;
  font-size: 15px;
  color: #dc2626;
  line-height: 1.8;
}
.quantity-input-row {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 15px;
  color: #334155;
  margin-top: 12px;
}

.result-display { padding: 32px 0; }

/* 实验3结果页样式 */
.result-summary { padding: 16px 0; }

.summary-subtitle {
  font-size: 16px;
  font-weight: 700;
  color: #1e293b;
  margin-bottom: 16px;
}

.rounds-table {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 24px;
  font-size: 14px;
}
.rounds-table th {
  text-align: left;
  padding: 8px 12px;
  color: #475569;
  font-weight: 600;
  border-bottom: 2px solid #e2e8f0;
  white-space: nowrap;
}
.rounds-table td {
  padding: 8px 12px;
  color: #334155;
  border-bottom: 1px solid #f1f5f9;
}
.rounds-table tbody tr:hover { background: #f8fafc; }
.profit-positive { color: var(--success-color); font-weight: 500; }
.profit-negative { color: var(--danger-color); font-weight: 500; }

.total-profit-line {
  font-size: 15px;
  color: #1e293b;
  margin: 20px 0 16px;
}

.payoff-explain {
  font-size: 14px;
  color: #475569;
  line-height: 1.8;
  margin-bottom: 16px;
}

.final-feedback {
  font-size: 15px;
  color: #1e293b;
  font-weight: 600;
  margin-top: 8px;
}

.red-text {
  color: #dc2626;
  font-weight: 700;
}

@media (max-width: 640px) {
  .mode-cards { grid-template-columns: 1fr; }
  .info-grid { grid-template-columns: 1fr; }
  .rounds-table { font-size: 12px; }
  .rounds-table th, .rounds-table td { padding: 6px 8px; }
}
</style>
