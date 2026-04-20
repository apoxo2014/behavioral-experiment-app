<template>
  <div class="page-container">
    <div class="elegant-card result-card">
      <div class="result-header">
        <el-icon :size="56" color="#10b981"><CircleCheckFilled /></el-icon>
        <h2 class="page-title" style="text-align: center; margin-top: 16px;">实验全部完成</h2>
        <p class="page-subtitle" style="text-align: center;">感谢您的认真参与！以下是您的收益明细</p>
      </div>

      <div v-if="loading" style="text-align: center; padding: 40px 0;">
        <el-icon class="is-loading" :size="32" color="#4f46e5"><Loading /></el-icon>
      </div>

      <div v-else-if="resultData" class="result-body">
        <div class="payoff-breakdown">
          <div class="payoff-item">
            <span class="payoff-label">基础报酬</span>
            <span class="payoff-value">{{ baseReward }} 元</span>
          </div>
          <div class="payoff-item">
            <span class="payoff-label">实验一收益</span>
            <span class="payoff-value" :class="payoffClass(resultData.exp1Payoff)">
              {{ formatPayoff(resultData.exp1Payoff) }} 元
            </span>
          </div>
          <div class="payoff-item sub-detail" v-if="resultData.exp1Validity === false">
            <span class="flag-text">⚠ 实验一认真检测未通过，收益计为0</span>
          </div>
          <div class="payoff-item">
            <span class="payoff-label">实验二收益</span>
            <span class="payoff-value" :class="payoffClass(resultData.exp2Payoff)">
              {{ formatPayoff(resultData.exp2Payoff) }} 元
            </span>
          </div>
          <div class="payoff-item sub-detail" v-if="resultData.exp2Validity === false">
            <span class="flag-text">⚠ 实验二认真检测未通过，收益计为0</span>
          </div>
          <div class="payoff-item">
            <span class="payoff-label">实验三收益</span>
            <span class="payoff-value" :class="payoffClass(resultData.exp3Payoff)">
              {{ formatPayoff(resultData.exp3Payoff) }} 元
            </span>
          </div>
          <div class="payoff-item sub-detail" v-if="resultData.exp3Validity === false">
            <span class="flag-text">⚠ 实验三认真检测未通过，收益计为0</span>
          </div>
          <div class="payoff-divider"></div>
          <div class="payoff-item total">
            <span class="payoff-label">最终总收益</span>
            <span class="payoff-value total-value">{{ formatPayoff(resultData.finalTotalPayment) }} 元</span>
          </div>
        </div>
      </div>

      <div v-else class="result-body" style="text-align: center; color: #94a3b8;">
        <p>实验尚未完成，暂无结果</p>
      </div>

      <div style="text-align: center; margin-top: 32px;">
        <el-button @click="router.push('/profile')" round>查看个人信息</el-button>
        <el-button type="primary" @click="router.push('/')" round>返回首页</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'

const router = useRouter()
const loading = ref(true)
const resultData = ref(null)
const baseReward = ref(10)

function formatPayoff(val) {
  if (val == null) return '0.00'
  const num = Number(val)
  return (num >= 0 ? '+' : '') + num.toFixed(2)
}

function payoffClass(val) {
  if (val == null) return ''
  return Number(val) >= 0 ? 'positive' : 'negative'
}

onMounted(async () => {
  try {
    const res = await api.get('/experiment/final-result')
    if (res.success) {
      resultData.value = res.result  // { exp1Payoff, exp2Payoff, exp3Payoff, finalTotalPayment, ... }
      baseReward.value = res.baseReward || 10
    }
  } catch (err) {
    console.error(err)
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.result-card { max-width: 560px; margin: 0 auto; }
.result-header { padding-bottom: 24px; border-bottom: 1px solid var(--border-color); }
.result-body { padding: 24px 0; }

.payoff-breakdown { display: flex; flex-direction: column; gap: 16px; }
.payoff-item { display: flex; justify-content: space-between; align-items: center; padding: 0 8px; }
.payoff-item.sub-detail { justify-content: flex-end; margin-top: -10px; }
.flag-text { font-size: 12px; color: #f59e0b; }
.payoff-label { font-size: 15px; color: #475569; }
.payoff-value { font-size: 16px; font-weight: 600; color: #1e293b; }
.payoff-value.positive { color: var(--success-color); }
.payoff-value.negative { color: var(--danger-color); }
.payoff-divider { height: 1px; background: var(--border-color); margin: 8px 0; }
.payoff-item.total { padding-top: 8px; }
.total-value { font-size: 24px; color: var(--primary-color); }
</style>
