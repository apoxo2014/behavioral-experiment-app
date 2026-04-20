<template>
  <div class="page-container">
    <!-- 介绍阶段 -->
    <div v-if="phase === 'intro'" class="elegant-card">
      <h2 class="page-title">实验1任务说明</h2>
      <div class="intro-content">
        <p>接下来，您将进行一项决策任务。在本任务中，您将面对若干组决策选择，每一组中包含两个不同的方案。不同方案在可能获得的结果及其发生概率上存在差异。请您在每一组中选择一个您更愿意接受的方案。您的选择将影响实验结果，并可能影响最终反馈收益。</p>
        <p>本任务中不存在"正确"或"错误"的答案，请您根据自身真实偏好作出选择。每一组决策相互独立，之前的选择不会影响后续决策。</p>
        <p class="warning-text">注意，若系统检测到不认真的选择或行为，将会直接没收该实验所得收益。</p>
      </div>
      <div style="text-align: center; margin-top: 32px;">
        <el-button type="primary" size="large" @click="startTest" round style="min-width: 180px;">
          进入理解测试
        </el-button>
      </div>
    </div>

    <!-- 理解测试 -->
    <div v-else-if="phase === 'test'" class="elegant-card">
      <h2 class="page-title">理解测试</h2>
      <p class="page-subtitle">请回答以下问题，全部答对后方可进入正式实验</p>

      <div class="test-questions">
        <div class="test-q" :class="{ 'q-wrong': testChecked && testAnswers.q1 !== 'B' }">
          <p><strong>1. 在接下来的任务中，您需要如何作出选择？</strong></p>
          <el-radio-group v-model="testAnswers.q1">
            <el-radio value="A">A. 在多个方案中同时选择</el-radio>
            <el-radio value="B">B. 在每一题中，从两个方案中选择一个</el-radio>
            <el-radio value="C">C. 对每个方案进行打分</el-radio>
            <el-radio value="D">D. 系统会自动替您选择</el-radio>
          </el-radio-group>
          <div v-if="testChecked && testAnswers.q1 !== 'B'" class="correct-hint">
            <span class="correct-icon">✓</span> 正确答案：B. 在每一题中，从两个方案中选择一个
          </div>
        </div>
        <div class="test-q" :class="{ 'q-wrong': testChecked && testAnswers.q2 !== 'C' }">
          <p><strong>2. 在本实验中，方案中所给出的概率表示什么？</strong></p>
          <el-radio-group v-model="testAnswers.q2">
            <el-radio value="A">A. 系统建议选择该方案的可能性</el-radio>
            <el-radio value="B">B. 该方案被系统选中的频率</el-radio>
            <el-radio value="C">C. 该方案中不同结果发生的真实概率</el-radio>
            <el-radio value="D">D. 与最终收益无关的随机数</el-radio>
          </el-radio-group>
          <div v-if="testChecked && testAnswers.q2 !== 'C'" class="correct-hint">
            <span class="correct-icon">✓</span> 正确答案：C. 该方案中不同结果发生的真实概率
          </div>
        </div>
        <div class="test-q" :class="{ 'q-wrong': testChecked && testAnswers.q3 !== 'C' }">
          <p><strong>3. 关于本实验中的选择，以下哪一项是正确的？</strong></p>
          <el-radio-group v-model="testAnswers.q3">
            <el-radio value="A">A. 每一题都有一个正确答案</el-radio>
            <el-radio value="B">B. 系统希望您选择收益最大的方案</el-radio>
            <el-radio value="C">C. 不存在正确或错误答案，请根据真实偏好选择</el-radio>
            <el-radio value="D">D. 应尽量选择概率最大的方案</el-radio>
          </el-radio-group>
          <div v-if="testChecked && testAnswers.q3 !== 'C'" class="correct-hint">
            <span class="correct-icon">✓</span> 正确答案：C. 不存在正确或错误答案，请根据真实偏好选择
          </div>
        </div>
      </div>

      <div v-if="testError" style="color: var(--danger-color); text-align: center; margin-top: 16px;">
        {{ testError }}
      </div>

      <div style="text-align: center; margin-top: 32px;">
        <el-button type="primary" size="large" @click="checkTest" round style="min-width: 180px;">
          {{ testChecked ? '重新提交' : '提交' }}
        </el-button>
      </div>
    </div>

    <!-- 正式实验 -->
    <div v-else-if="phase === 'running'" class="elegant-card">
      <div class="exp-header">
        <h2 class="page-title">实验一</h2>
        <span class="q-counter">第 {{ currentQ }} / {{ totalQ }} 题</span>
      </div>

      <div class="progress-bar-container">
        <div class="progress-bar-fill" :style="{ width: (currentQ / totalQ * 100) + '%' }"></div>
      </div>

      <div v-if="currentQuestion" class="question-area">
        <p class="question-prompt">
          请在以下两个方案中选择一个：
        </p>

        <div class="options-grid">
          <div class="option-card" :class="{ selected: selectedChoice === 'A' }" @click="selectedChoice = 'A'">
            <div class="option-badge a">方案 A</div>
            <div class="option-detail">
              确定获得 <strong>{{ config.optionA }} 元</strong>
            </div>
          </div>

          <div class="option-card" :class="{ selected: selectedChoice === 'B' }" @click="selectedChoice = 'B'">
            <div class="option-badge b">方案 B</div>
            <div class="option-detail">
              <strong>{{ (currentQuestion.prob_high * 100).toFixed(0) }}%</strong> 概率获得 <strong>{{ config.optionBHigh }} 元</strong>
              <br />
              <strong>{{ (currentQuestion.prob_low * 100).toFixed(0) }}%</strong> 概率获得 <strong>{{ config.optionBLow }} 元</strong>
            </div>
          </div>
        </div>

        <div style="text-align: center; margin-top: 32px;">
          <el-button type="primary" size="large" :disabled="!selectedChoice" :loading="submitting" @click="submitAnswer" round style="min-width: 180px;">
            确认提交
          </el-button>
        </div>
      </div>
    </div>

    <!-- 结果阶段 -->
    <div v-else-if="phase === 'result'" class="elegant-card">
      <h2 class="page-title" style="text-align: center;">实验一结果</h2>

      <div v-if="resultData" class="result-display">
        <p style="text-align: center; color: #64748b; margin-bottom: 24px;">
          系统随机抽取了第 <strong>{{ resultData.selectedQuestion }}</strong> 题
        </p>
        <p style="text-align: center; color: #64748b;">
          您的选择：<strong>方案 {{ resultData.choice }}</strong>
        </p>
        <div class="result-modal-value" :class="{ positive: resultData.payoff > 0 }">
          {{ resultData.payoff >= 0 ? '+' : '' }}{{ resultData.payoff }} 元
        </div>
        <p style="text-align: center; color: #94a3b8; font-size: 13px;">
          {{ countdown > 0 ? `${countdown} 秒后自动进入下一实验` : '即将跳转...' }}
        </p>
      </div>

      <div style="text-align: center; margin-top: 24px;">
        <el-button type="primary" size="large" @click="goNext" round style="min-width: 180px;">
          进入实验二
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useExperimentStore } from '@/stores/experiment'
import { ElMessage } from 'element-plus'
import api from '@/api'

const router = useRouter()
const expStore = useExperimentStore()

const phase = ref('intro')
const config = reactive({ optionA: 2, optionBHigh: 5, optionBLow: 0, questions: [] })
const currentQ = ref(1)
const totalQ = ref(10)
const selectedChoice = ref('')
const submitting = ref(false)
const resultData = ref(null)
const countdown = ref(60)
let countdownTimer = null
let qStartTime = 0

const testAnswers = reactive({ q1: '', q2: '', q3: '' })
const testError = ref('')
const testChecked = ref(false)

const currentQuestion = computed(() => {
  return config.questions.find(q => q.id === currentQ.value) || null
})

async function loadConfig() {
  const res = await api.get('/experiment/exp1/questions')
  if (res.success) {
    config.optionA = res.optionA
    config.optionBHigh = res.optionBHigh
    config.optionBLow = res.optionBLow
    config.questions = res.questions
    totalQ.value = res.questions.length
  }
}

async function initPhase() {
  await expStore.fetchProgress()
  const stage = expStore.progress?.currentStage
  if (stage === 'exp1_intro') phase.value = 'intro'
  else if (stage === 'exp1_test') phase.value = 'test'
  else if (stage === 'exp1_running') {
    phase.value = 'running'
    currentQ.value = (expStore.progress.currentQuestionNum || 0) + 1
    if (currentQ.value > totalQ.value) {
      await expStore.advanceStage('exp1_result')
      phase.value = 'result'
      loadResult()
    } else {
      qStartTime = Date.now()
    }
  }
  else if (stage === 'exp1_result') {
    phase.value = 'result'
    loadResult()
  }
  else {
    router.push('/')
  }
}

async function startTest() {
  await expStore.advanceStage('exp1_test')
  phase.value = 'test'
}

function checkTest() {
  if (testAnswers.q1 !== 'B' || testAnswers.q2 !== 'C' || testAnswers.q3 !== 'C') {
    testChecked.value = true
    testError.value = '部分答案不正确，请查看正确答案后重新作答'
    return
  }
  testError.value = ''
  testChecked.value = false
  startExperiment()
}

async function startExperiment() {
  await expStore.advanceStage('exp1_running')
  phase.value = 'running'
  currentQ.value = 1
  qStartTime = Date.now()
}

async function submitAnswer() {
  if (!selectedChoice.value) return
  submitting.value = true

  const now = Date.now()
  try {
    await api.post('/experiment/exp1/submit', {
      questionId: currentQ.value,
      choice: selectedChoice.value,
      qStartTime: qStartTime,
      qEndTime: now,
      decisionTimeMs: now - qStartTime,
    })

    if (currentQ.value >= totalQ.value) {
      await expStore.advanceStage('exp1_result')
      phase.value = 'result'
      loadResult()
    } else {
      currentQ.value++
      selectedChoice.value = ''
      qStartTime = Date.now()
    }
  } catch (err) {
    ElMessage.error(err?.message || '提交失败')
  } finally {
    submitting.value = false
  }
}

async function loadResult() {
  const res = await api.get('/experiment/exp1/result')
  if (res.success) {
    resultData.value = res
  }
  startCountdown()
}

function startCountdown() {
  countdown.value = 60
  countdownTimer = setInterval(() => {
    countdown.value--
    if (countdown.value <= 0) {
      clearInterval(countdownTimer)
      goNext()
    }
  }, 1000)
}

async function goNext() {
  if (countdownTimer) clearInterval(countdownTimer)
  await expStore.advanceStage('exp2_intro')
  router.push('/exp2')
}

onMounted(async () => {
  await loadConfig()
  await initPhase()
})

onUnmounted(() => {
  if (countdownTimer) clearInterval(countdownTimer)
})
</script>

<style scoped>
.exp-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.q-counter {
  font-size: 14px;
  color: var(--text-secondary);
  font-weight: 500;
}

.intro-content {
  line-height: 2;
  color: #475569;
  font-size: 15px;
}

.intro-content p {
  margin: 16px 0;
  text-indent: 2em;
}

.warning-text {
  color: var(--danger-color);
  font-weight: 500;
}

.test-questions {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.test-q p {
  margin-bottom: 12px;
  color: #334155;
}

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

.question-prompt {
  font-size: 16px;
  color: #334155;
  font-weight: 500;
  margin-bottom: 24px;
  text-align: center;
}

.options-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.option-badge {
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 12px;
  padding: 4px 12px;
  border-radius: 6px;
  display: inline-block;
}

.option-badge.a { background: #eef2ff; color: #4f46e5; }
.option-badge.b { background: #f5f3ff; color: #7c3aed; }

.option-detail {
  font-size: 15px;
  color: #334155;
  line-height: 1.8;
}

.result-display {
  padding: 32px 0;
}

@media (max-width: 640px) {
  .options-grid {
    grid-template-columns: 1fr;
  }
}
</style>
