<template>
  <div class="page-container">
    <!-- 顶部导航 -->
    <div class="top-bar">
      <div class="top-bar-left">
        <el-icon :size="20" color="#4f46e5"><DataAnalysis /></el-icon>
        <span class="app-name">行为实验系统</span>
      </div>
      <div class="top-bar-right">
        <el-button text @click="router.push('/profile')">
          <el-icon><User /></el-icon>
          <span style="margin-left: 4px;">{{ userStore.user?.realName || userStore.user?.username }}</span>
        </el-button>
        <el-button text type="danger" @click="handleLogout">
          <el-icon><SwitchButton /></el-icon>
        </el-button>
      </div>
    </div>

    <div v-if="expStore.loading" style="text-align: center; padding: 80px 0;">
      <el-icon class="is-loading" :size="32" color="#4f46e5"><Loading /></el-icon>
      <p style="margin-top: 12px; color: #64748b;">加载中...</p>
    </div>

    <template v-else-if="expStore.progress">
      <!-- 知情同意页面 -->
      <div v-if="!expStore.progress.consentAgreed" class="consent-section">
        <div class="elegant-card">
          <h2 class="page-title">知情同意书</h2>
          <div class="consent-content">
            <p>尊敬的参与者，您好！</p>
            <p>感谢您参与本次行为经济学实验研究。在开始实验之前，请仔细阅读以下内容：</p>
            <h3>实验目的</h3>
            <p>本实验旨在研究个体在不确定性环境下的决策行为，包括风险偏好、前景理论相关参数以及数据交易情景下的决策模式。</p>
            <h3>实验流程</h3>
            <p>本实验共包含三个部分：</p>
            <ul>
              <li><strong>实验一</strong>：风险偏好测量（约5-10分钟）</li>
              <li><strong>实验二</strong>：前景理论参数化实验（约10-15分钟）</li>
              <li><strong>实验三</strong>：数据交易情景决策实验（约15-20分钟）</li>
            </ul>
            <h3>报酬说明</h3>
            <p>您将获得 <strong>10元基础报酬</strong>，加上三项实验中的实际收益。其中，<strong>实验一</strong>和<strong>实验二</strong>在实验结束后将随机抽取一道题目，根据您的选择和概率计算实际收益；<strong>实验三</strong>则按照累计利润折算计算收益。</p>
            <h3>注意事项</h3>
            <ul>
              <li>实验过程中请认真作答，您的每个选择都可能影响最终收益</li>
              <li>实验流程不可逆，提交后无法返回修改</li>
              <li>如中途退出，下次登录将从断点处继续</li>
              <li>系统将记录您的作答时间，请勿过快作答</li>
            </ul>
            <h3>隐私保护</h3>
            <p>您的个人信息和实验数据将严格保密，仅用于学术研究目的。</p>
          </div>
          <div style="text-align: center; margin-top: 32px;">
            <el-checkbox v-model="consentChecked" style="margin-bottom: 16px;">
              我已阅读并理解上述内容，自愿参与本次实验
            </el-checkbox>
            <br />
            <el-button type="primary" size="large" :disabled="!consentChecked" @click="handleConsent"
              style="min-width: 200px; height: 48px; font-size: 16px; border-radius: 10px;">
              同意并开始实验
            </el-button>
          </div>
        </div>
      </div>

      <!-- 实验流程导航 -->
      <div v-else class="experiment-nav">
        <h2 class="page-title">实验进度</h2>
        <p class="page-subtitle">请按顺序完成以下三项实验</p>

        <div class="stage-cards">
          <div v-for="(stage, idx) in stages" :key="stage.key" class="stage-card" :class="{ active: isCurrentStage(stage), completed: isCompleted(stage), locked: isLocked(stage) }">
            <div class="stage-number">{{ idx + 1 }}</div>
            <div class="stage-info">
              <h3>{{ stage.title }}</h3>
              <p>{{ stage.desc }}</p>
            </div>
            <div class="stage-action">
              <el-button v-if="isCurrentStage(stage)" type="primary" @click="goToStage(stage)" round>
                {{ getButtonText(stage) }}
              </el-button>
              <el-tag v-else-if="isCompleted(stage)" type="success" effect="plain" round>已完成</el-tag>
              <el-tag v-else type="info" effect="plain" round>未开始</el-tag>
            </div>
          </div>
        </div>

        <!-- 已完成全部实验 -->
        <div v-if="expStore.progress.currentStage === 'completed'" class="completed-banner">
          <el-icon :size="48" color="#10b981"><CircleCheckFilled /></el-icon>
          <h3>所有实验已完成</h3>
          <p>感谢您的参与！</p>
          <el-button type="primary" size="large" @click="router.push('/result')" round style="margin-top: 16px;">
            查看收益
          </el-button>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useExperimentStore } from '@/stores/experiment'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()
const expStore = useExperimentStore()
const consentChecked = ref(false)

const stages = [
  { key: 'exp1', title: '实验一：风险偏好测量', desc: 'Holt-Laury 风险偏好量表，共10道选择题', stagePrefix: 'exp1', route: '/exp1' },
  { key: 'exp2', title: '实验二：前景理论参数化', desc: '收益域、损失域、混合域共21道选择题', stagePrefix: 'exp2', route: '/exp2' },
  { key: 'exp3', title: '实验三：数据交易情景决策', desc: '6轮正式实验 + 1轮认真检测', stagePrefix: 'exp3', route: '/exp3' },
]

const stageOrder = ['not_started', 'exp1_intro', 'exp1_test', 'exp1_running', 'exp1_result',
  'exp2_intro', 'exp2_test', 'exp2_running', 'exp2_result',
  'exp3_intro', 'exp3_test', 'exp3_running', 'exp3_result', 'completed']

function isCurrentStage(stage) {
  const cs = expStore.progress?.currentStage || ''
  return cs.startsWith(stage.stagePrefix)
}

function isCompleted(stage) {
  const cs = expStore.progress?.currentStage || ''
  const csIdx = stageOrder.indexOf(cs)
  const stageEndIdx = stageOrder.indexOf(stage.stagePrefix + '_result')
  return csIdx > stageEndIdx
}

function isLocked(stage) {
  return !isCurrentStage(stage) && !isCompleted(stage)
}

function getButtonText(stage) {
  const cs = expStore.progress?.currentStage || ''
  if (cs === stage.stagePrefix + '_intro') return '开始'
  if (cs === stage.stagePrefix + '_result') return '查看结果'
  return '继续'
}

function goToStage(stage) {
  router.push(stage.route)
}

async function handleConsent() {
  try {
    await expStore.agreeConsent()
    ElMessage.success('已同意知情同意书')
  } catch (err) {
    ElMessage.error('操作失败')
  }
}

async function handleLogout() {
  await userStore.logout()
  router.push('/login')
}

onMounted(() => {
  expStore.fetchProgress()
})
</script>

<style scoped>
.top-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 32px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--border-color);
}

.top-bar-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.app-name {
  font-weight: 600;
  font-size: 16px;
  color: var(--text-primary);
}

.top-bar-right {
  display: flex;
  align-items: center;
  gap: 4px;
}

.consent-content {
  max-height: 400px;
  overflow-y: auto;
  padding: 16px 0;
  line-height: 1.8;
  color: #475569;
  font-size: 14px;
}

.consent-content h3 {
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
  margin: 20px 0 8px;
}

.consent-content ul {
  padding-left: 20px;
  margin: 8px 0;
}

.consent-content li {
  margin: 4px 0;
}

.stage-cards {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-top: 24px;
}

.stage-card {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 24px;
  background: white;
  border: 1px solid var(--border-color);
  border-radius: var(--radius);
  transition: all 0.2s ease;
}

.stage-card.active {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.08);
}

.stage-card.completed {
  background: #f0fdf4;
  border-color: #bbf7d0;
}

.stage-card.locked {
  opacity: 0.5;
}

.stage-number {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  background: linear-gradient(135deg, #4f46e5, #7c3aed);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 18px;
  flex-shrink: 0;
}

.stage-card.completed .stage-number {
  background: linear-gradient(135deg, #10b981, #34d399);
}

.stage-card.locked .stage-number {
  background: #cbd5e1;
}

.stage-info {
  flex: 1;
}

.stage-info h3 {
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 4px;
}

.stage-info p {
  font-size: 13px;
  color: #64748b;
}

.stage-action {
  flex-shrink: 0;
}

.completed-banner {
  text-align: center;
  padding: 48px 0;
  margin-top: 32px;
}

.completed-banner h3 {
  font-size: 22px;
  font-weight: 700;
  color: #1e293b;
  margin: 16px 0 8px;
}

.completed-banner p {
  color: #64748b;
}
</style>
