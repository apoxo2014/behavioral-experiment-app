<template>
  <div>
    <h2 class="page-title">实验总览</h2>
    <p class="page-subtitle">查看实验整体进度与统计数据</p>

    <div v-if="loading" style="text-align: center; padding: 60px 0;">
      <el-icon class="is-loading" :size="32" color="#4f46e5"><Loading /></el-icon>
    </div>

    <template v-else>
      <div class="stat-cards">
        <div class="stat-card">
          <div class="stat-icon" style="background: #eef2ff;">
            <el-icon :size="24" color="#4f46e5"><User /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.totalSubjects }}</span>
            <span class="stat-label">被试总数</span>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon" style="background: #f0fdf4;">
            <el-icon :size="24" color="#10b981"><CircleCheckFilled /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.completed }}</span>
            <span class="stat-label">已完成</span>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon" style="background: #fffbeb;">
            <el-icon :size="24" color="#f59e0b"><Clock /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.inProgress }}</span>
            <span class="stat-label">进行中</span>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon" style="background: #fef2f2;">
            <el-icon :size="24" color="#ef4444"><WarningFilled /></el-icon>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.notStarted }}</span>
            <span class="stat-label">未开始</span>
          </div>
        </div>
      </div>

      <div class="elegant-card" style="margin-top: 24px;">
        <h3 style="font-size: 16px; font-weight: 600; margin-bottom: 16px;">进度分布</h3>
        <div class="stage-progress">
          <div class="stage-bar" v-for="stage in stageStats" :key="stage.name">
            <span class="stage-name">{{ stage.name }}</span>
            <div class="bar-track">
              <div class="bar-fill" :style="{ width: stage.percent + '%', background: stage.color }"></div>
            </div>
            <span class="stage-count">{{ stage.count }} / {{ stats.totalSubjects }}</span>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '@/api'

const loading = ref(true)
// 后端 /admin/stats 返回: { totalSubjects, activeSubjects, completed, inProgress, notStarted }
const stats = ref({
  totalSubjects: 0,
  activeSubjects: 0,
  completed: 0,
  inProgress: 0,
  notStarted: 0,
})

const stageStats = computed(() => {
  const total = stats.value.totalSubjects || 1
  return [
    { name: '已完成', count: stats.value.completed, percent: (stats.value.completed / total * 100).toFixed(0), color: 'linear-gradient(90deg, #10b981, #34d399)' },
    { name: '进行中', count: stats.value.inProgress, percent: (stats.value.inProgress / total * 100).toFixed(0), color: 'linear-gradient(90deg, #f59e0b, #fbbf24)' },
    { name: '未开始', count: stats.value.notStarted, percent: (stats.value.notStarted / total * 100).toFixed(0), color: 'linear-gradient(90deg, #a78bfa, #c4b5fd)' },
  ]
})

onMounted(async () => {
  try {
    const res = await api.get('/admin/stats')
    if (res.success && res.stats) {
      stats.value = res.stats
    }
  } catch (err) {
    console.error('加载统计失败', err)
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.stat-cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.stat-card {
  background: white; border-radius: var(--radius); border: 1px solid var(--border-color);
  padding: 24px; display: flex; align-items: center; gap: 16px;
  box-shadow: var(--shadow-sm); transition: transform 0.2s, box-shadow 0.2s;
}
.stat-card:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.08); }
.stat-icon { width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; }
.stat-value { font-size: 28px; font-weight: 700; color: #1e293b; display: block; }
.stat-label { font-size: 13px; color: #64748b; }

.stage-progress { display: flex; flex-direction: column; gap: 16px; }
.stage-bar { display: flex; align-items: center; gap: 12px; }
.stage-name { width: 80px; font-size: 13px; color: #475569; flex-shrink: 0; }
.bar-track { flex: 1; height: 8px; background: #e2e8f0; border-radius: 4px; overflow: hidden; }
.bar-fill { height: 100%; border-radius: 4px; transition: width 0.4s ease; }
.stage-count { font-size: 13px; color: #94a3b8; width: 80px; text-align: right; flex-shrink: 0; }

@media (max-width: 768px) { .stat-cards { grid-template-columns: repeat(2, 1fr); } }
</style>
