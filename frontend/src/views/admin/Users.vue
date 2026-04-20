<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
      <div>
        <h2 class="page-title">用户管理</h2>
        <p class="page-subtitle" style="margin-bottom: 0;">管理被试账号、重置密码、查看实验进度</p>
      </div>
      <el-button type="primary" @click="showBatchDialog = true" round>
        <el-icon><Plus /></el-icon> 批量生成账号
      </el-button>
    </div>

    <div class="elegant-card" style="padding: 0; overflow: hidden;">
      <el-table :data="subjects" v-loading="loading" style="width: 100%;" stripe>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="username" label="用户名" width="140" />
        <el-table-column prop="realName" label="真实姓名" width="120">
          <template #default="{ row }">{{ row.realName || '-' }}</template>
        </el-table-column>
        <el-table-column label="实验进度" width="140">
          <template #default="{ row }">
            <el-tag :type="stageType(row.progress?.currentStage)" size="small" effect="plain">
              {{ stageLabel(row.progress?.currentStage) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="isActive" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.isActive ? 'success' : 'danger'" size="small">
              {{ row.isActive ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="总收益" width="100">
          <template #default="{ row }">
            {{ row.result?.finalTotalPayment != null ? row.result.finalTotalPayment.toFixed(2) + ' 元' : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="resetPassword(row)">重置密码</el-button>
            <el-button text type="warning" size="small" @click="toggleActive(row)">
              {{ row.isActive ? '禁用' : '启用' }}
            </el-button>
            <el-button text size="small" @click="editName(row)">编辑姓名</el-button>
            <el-popconfirm title="确定删除该用户？" @confirm="deleteUser(row)">
              <template #reference>
                <el-button text type="danger" size="small">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 批量生成对话框 -->
    <el-dialog v-model="showBatchDialog" title="批量生成被试账号" width="460px" center>
      <el-form :model="batchForm" label-position="top">
        <el-form-item label="用户名前缀">
          <el-input v-model="batchForm.prefix" placeholder="如：S" />
        </el-form-item>
        <el-form-item label="生成数量">
          <el-input-number v-model="batchForm.count" :min="1" :max="200" style="width: 100%;" />
        </el-form-item>
      </el-form>
      <p style="font-size: 13px; color: #94a3b8;">
        将生成 {{ batchForm.count }} 个账号，默认密码为 123456，编号自动递增
      </p>
      <template #footer>
        <el-button @click="showBatchDialog = false">取消</el-button>
        <el-button type="primary" :loading="batchLoading" @click="batchCreate">确认生成</el-button>
      </template>
    </el-dialog>

    <!-- 批量生成结果对话框 -->
    <el-dialog v-model="showResultDialog" title="账号生成成功" width="520px" center>
      <el-table :data="createdAccounts" max-height="400" stripe>
        <el-table-column prop="username" label="用户名" />
        <el-table-column prop="password" label="初始密码" />
      </el-table>
      <template #footer>
        <el-button type="primary" @click="showResultDialog = false">确定</el-button>
      </template>
    </el-dialog>

    <!-- 编辑姓名对话框 -->
    <el-dialog v-model="showEditDialog" title="编辑姓名" width="400px" center>
      <el-input v-model="editingName" placeholder="请输入真实姓名" />
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="saveEditName">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/api'

const loading = ref(true)
const subjects = ref([])
const showBatchDialog = ref(false)
const batchLoading = ref(false)
const showResultDialog = ref(false)
const createdAccounts = ref([])
const showEditDialog = ref(false)
const editingUser = ref(null)
const editingName = ref('')

const batchForm = reactive({
  prefix: 'S',
  count: 10,
})

function stageLabel(stage) {
  const map = {
    not_started: '未开始', exp1_intro: '实验一', exp1_test: '实验一', exp1_running: '实验一',
    exp1_result: '实验一完成', exp2_intro: '实验二', exp2_test: '实验二', exp2_running: '实验二',
    exp2_result: '实验二完成', exp3_intro: '实验三', exp3_test: '实验三', exp3_running: '实验三',
    exp3_result: '实验三完成', completed: '全部完成',
  }
  return map[stage] || stage || '未开始'
}

function stageType(stage) {
  if (!stage || stage === 'not_started') return 'info'
  if (stage === 'completed') return 'success'
  if (stage.includes('result')) return ''
  return 'warning'
}

async function loadSubjects() {
  loading.value = true
  try {
    const res = await api.get('/admin/subjects')
    if (res.success) subjects.value = res.subjects
  } catch {} finally { loading.value = false }
}

async function batchCreate() {
  batchLoading.value = true
  try {
    // 后端只接收 count 和 prefix
    const res = await api.post('/admin/subjects/batch-create', {
      count: batchForm.count,
      prefix: batchForm.prefix,
    })
    if (res.success) {
      // res.created 是账号数组 [{username, password}, ...]
      createdAccounts.value = res.created
      ElMessage.success(`成功创建 ${res.count} 个账号`)
      showBatchDialog.value = false
      showResultDialog.value = true
      loadSubjects()
    }
  } catch (err) {
    ElMessage.error(err?.message || '创建失败')
  } finally { batchLoading.value = false }
}

async function resetPassword(user) {
  try {
    // 后端 reset-password 成功返回 { success: true }，密码固定重置为 123456
    const res = await api.post(`/admin/subjects/${user.id}/reset-password`)
    if (res.success) ElMessage.success('密码已重置为：123456')
  } catch (err) { ElMessage.error('重置失败') }
}

async function toggleActive(user) {
  try {
    await api.post(`/admin/subjects/${user.id}/toggle-active`)
    user.isActive = !user.isActive
    ElMessage.success(user.isActive ? '已启用' : '已禁用')
  } catch { ElMessage.error('操作失败') }
}

async function deleteUser(user) {
  try {
    await api.delete(`/admin/subjects/${user.id}`)
    ElMessage.success('已删除')
    loadSubjects()
  } catch { ElMessage.error('删除失败') }
}

function editName(user) {
  editingUser.value = user
  editingName.value = user.realName || ''
  showEditDialog.value = true
}

async function saveEditName() {
  try {
    await api.post(`/admin/subjects/${editingUser.value.id}/update-name`, { realName: editingName.value })
    editingUser.value.realName = editingName.value
    showEditDialog.value = false
    ElMessage.success('已更新')
  } catch { ElMessage.error('更新失败') }
}

onMounted(loadSubjects)
</script>
