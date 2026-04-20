<template>
  <div class="first-login-page">
    <div class="first-login-container">
      <div class="header">
        <el-icon :size="28" color="#4f46e5"><Setting /></el-icon>
        <h2>初始设置</h2>
        <p>首次登录需要修改密码并填写真实姓名</p>
      </div>

      <el-form ref="formRef" :model="form" :rules="rules" label-position="top" class="setup-form">
        <el-form-item label="真实姓名" prop="realName">
          <el-input v-model="form.realName" placeholder="请输入您的真实姓名" size="large" />
        </el-form-item>
        <el-form-item label="新密码" prop="newPassword">
          <el-input v-model="form.newPassword" type="password" placeholder="请设置新密码（至少6位）" size="large" show-password />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input v-model="form.confirmPassword" type="password" placeholder="请再次输入新密码" size="large" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" size="large" :loading="loading" @click="handleSubmit" style="width: 100%; height: 48px; font-size: 16px; border-radius: 10px;">
            确认并进入实验
          </el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()
const formRef = ref(null)
const loading = ref(false)

const form = reactive({
  realName: '',
  newPassword: '',
  confirmPassword: '',
})

const validateConfirm = (rule, value, callback) => {
  if (value !== form.newPassword) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  realName: [{ required: true, message: '请输入真实姓名', trigger: 'blur' }],
  newPassword: [
    { required: true, message: '请设置新密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少6位', trigger: 'blur' },
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validateConfirm, trigger: 'blur' },
  ],
}

async function handleSubmit() {
  try {
    await formRef.value.validate()
  } catch { return }

  loading.value = true
  try {
    const res = await userStore.firstLoginSetup(form.newPassword, form.realName)
    if (res.success) {
      ElMessage.success('设置成功，即将进入实验')
      router.push('/')
    }
  } catch (err) {
    ElMessage.error(err?.message || '设置失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.first-login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.first-login-container {
  width: 100%;
  max-width: 460px;
  background: white;
  border-radius: 20px;
  padding: 48px 40px;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
}

.header {
  text-align: center;
  margin-bottom: 32px;
}

.header h2 {
  font-size: 22px;
  font-weight: 700;
  color: #1e293b;
  margin: 12px 0 8px;
}

.header p {
  font-size: 14px;
  color: #64748b;
}

.setup-form :deep(.el-form-item__label) {
  font-weight: 500;
  color: #334155;
}

.setup-form :deep(.el-input__wrapper) {
  border-radius: 10px;
}
</style>
