<template>
  <div class="page-container">
    <div class="top-bar">
      <el-button text @click="router.push('/')"><el-icon><ArrowLeft /></el-icon> 返回</el-button>
    </div>

    <div class="elegant-card profile-card">
      <div class="profile-header">
        <div class="avatar">
          <el-icon :size="32" color="white"><User /></el-icon>
        </div>
        <h2>{{ userStore.user?.realName || userStore.user?.username }}</h2>
        <p class="username">账号：{{ userStore.user?.username }}</p>
      </div>

      <div class="info-section">
        <h3>个人信息</h3>
        <div class="info-row">
          <span class="label">用户名</span>
          <span class="value">{{ userStore.user?.username }}</span>
        </div>
        <div class="info-row">
          <span class="label">真实姓名</span>
          <span class="value">{{ userStore.user?.realName || '未填写' }}</span>
        </div>
        <div class="info-row">
          <span class="label">角色</span>
          <el-tag size="small" type="primary">被试</el-tag>
        </div>
      </div>

      <div class="info-section" v-if="resultData">
        <h3>收益汇总</h3>
        <div class="info-row">
          <span class="label">基础报酬</span>
          <span class="value">{{ baseReward }} 元</span>
        </div>
        <div class="info-row">
          <span class="label">实验一</span>
          <span class="value">{{ fmtNum(resultData.exp1Payoff) }} 元</span>
        </div>
        <div class="info-row">
          <span class="label">实验二</span>
          <span class="value">{{ fmtNum(resultData.exp2Payoff) }} 元</span>
        </div>
        <div class="info-row">
          <span class="label">实验三</span>
          <span class="value">{{ fmtNum(resultData.exp3Payoff) }} 元</span>
        </div>
        <div class="info-row total">
          <span class="label">总收益</span>
          <span class="value total-value">{{ fmtNum(resultData.finalTotalPayment) }} 元</span>
        </div>
      </div>

      <div class="info-section" v-else>
        <h3>收益汇总</h3>
        <p style="color: #94a3b8; font-size: 14px;">实验尚未完成，暂无收益数据</p>
      </div>

      <div class="info-section">
        <h3>修改密码</h3>
        <el-form :model="pwdForm" label-position="top" style="max-width: 360px;">
          <el-form-item label="当前密码">
            <el-input v-model="pwdForm.oldPassword" type="password" show-password />
          </el-form-item>
          <el-form-item label="新密码">
            <el-input v-model="pwdForm.newPassword" type="password" show-password />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="changePassword" :loading="changingPwd">修改密码</el-button>
          </el-form-item>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import api from '@/api'

const router = useRouter()
const userStore = useUserStore()
const resultData = ref(null)
const baseReward = ref(10)
const changingPwd = ref(false)
const pwdForm = reactive({ oldPassword: '', newPassword: '' })

function fmtNum(val) {
  if (val == null) return '0.00'
  return Number(val).toFixed(2)
}

async function changePassword() {
  if (!pwdForm.oldPassword || !pwdForm.newPassword) {
    ElMessage.warning('请填写完整')
    return
  }
  changingPwd.value = true
  try {
    await api.post('/auth/change-password', pwdForm)
    ElMessage.success('密码修改成功')
    pwdForm.oldPassword = ''
    pwdForm.newPassword = ''
  } catch (err) {
    ElMessage.error(err?.message || '修改失败')
  } finally {
    changingPwd.value = false
  }
}

onMounted(async () => {
  try {
    const res = await api.get('/experiment/final-result')
    if (res.success) {
      resultData.value = res.result  // { exp1Payoff, exp2Payoff, exp3Payoff, finalTotalPayment, ... }
      baseReward.value = res.baseReward || 10
    }
  } catch {
    // 实验未完成时 404 是正常的
  }
})
</script>

<style scoped>
.profile-card { max-width: 560px; margin: 0 auto; }

.profile-header { text-align: center; padding-bottom: 24px; border-bottom: 1px solid var(--border-color); }
.avatar {
  width: 72px; height: 72px; border-radius: 50%;
  background: linear-gradient(135deg, #4f46e5, #7c3aed);
  display: flex; align-items: center; justify-content: center;
  margin: 0 auto 16px;
}
.profile-header h2 { font-size: 22px; font-weight: 700; color: #1e293b; }
.username { font-size: 14px; color: #94a3b8; margin-top: 4px; }

.info-section { padding: 24px 0; border-bottom: 1px solid var(--border-color); }
.info-section:last-child { border-bottom: none; }
.info-section h3 { font-size: 16px; font-weight: 600; color: #1e293b; margin-bottom: 16px; }

.info-row { display: flex; justify-content: space-between; align-items: center; padding: 8px 0; }
.info-row .label { font-size: 14px; color: #64748b; }
.info-row .value { font-size: 14px; font-weight: 500; color: #1e293b; }
.info-row.total { padding-top: 12px; border-top: 1px solid var(--border-color); margin-top: 8px; }
.total-value { font-size: 18px; color: var(--primary-color); font-weight: 700; }

.top-bar { margin-bottom: 24px; }
</style>
