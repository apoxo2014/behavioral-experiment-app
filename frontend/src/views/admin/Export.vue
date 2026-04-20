<template>
  <div>
    <h2 class="page-title">数据导出</h2>
    <p class="page-subtitle">一键导出所有实验数据为Excel文件</p>

    <div class="elegant-card" style="max-width: 640px;">
      <div class="export-info">
        <el-icon :size="48" color="#4f46e5"><Download /></el-icon>
        <h3>导出实验数据</h3>
        <p>导出的Excel文件包含以下4个Sheet：</p>
      </div>

      <div class="sheet-list">
        <div class="sheet-item">
          <div class="sheet-icon" style="background: #eef2ff; color: #4f46e5;">1</div>
          <div>
            <h4>被试总表</h4>
            <p>用户名、姓名、实验进度、各实验收益、总收益、认真检测标记</p>
          </div>
        </div>
        <div class="sheet-item">
          <div class="sheet-icon" style="background: #f0fdf4; color: #10b981;">2</div>
          <div>
            <h4>实验一明细</h4>
            <p>每道题的选择、概率、反应时间（毫秒）、随机种子、有效性标记</p>
          </div>
        </div>
        <div class="sheet-item">
          <div class="sheet-icon" style="background: #fffbeb; color: #f59e0b;">3</div>
          <div>
            <h4>实验二明细</h4>
            <p>每道题的域类型、选择、概率、反应时间（毫秒）、随机种子、有效性标记</p>
          </div>
        </div>
        <div class="sheet-item">
          <div class="sheet-icon" style="background: #fef2f2; color: #ef4444;">4</div>
          <div>
            <h4>实验三明细</h4>
            <p>每轮的采购模式、采购量、真实需求、利润、反应时间（毫秒）、随机种子</p>
          </div>
        </div>
      </div>

      <div style="text-align: center; margin-top: 32px;">
        <el-button type="primary" size="large" :loading="exporting" @click="handleExport" round style="min-width: 200px;">
          <el-icon><Download /></el-icon> 导出Excel
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'

const exporting = ref(false)

async function handleExport() {
  exporting.value = true
  try {
    const response = await fetch('/api/export/excel', {
      method: 'GET',
      credentials: 'include',
    })
    if (!response.ok) throw new Error('导出失败')

    const blob = await response.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `实验数据_${new Date().toISOString().slice(0, 10)}.xlsx`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (err) {
    ElMessage.error('导出失败')
  } finally {
    exporting.value = false
  }
}
</script>

<style scoped>
.export-info { text-align: center; margin-bottom: 32px; }
.export-info h3 { font-size: 20px; font-weight: 700; color: #1e293b; margin: 16px 0 8px; }
.export-info p { font-size: 14px; color: #64748b; }

.sheet-list { display: flex; flex-direction: column; gap: 12px; }
.sheet-item {
  display: flex; align-items: flex-start; gap: 16px;
  padding: 16px; background: #f8fafc; border-radius: 10px; border: 1px solid #e2e8f0;
}
.sheet-icon {
  width: 36px; height: 36px; border-radius: 8px;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 14px; flex-shrink: 0;
}
.sheet-item h4 { font-size: 14px; font-weight: 600; color: #1e293b; margin-bottom: 4px; }
.sheet-item p { font-size: 12px; color: #64748b; line-height: 1.5; }
</style>
