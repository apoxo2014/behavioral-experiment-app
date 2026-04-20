<template>
  <div class="admin-layout">
    <aside class="sidebar">
      <div class="sidebar-header">
        <el-icon :size="24" color="#818cf8"><DataAnalysis /></el-icon>
        <h1>管理后台</h1>
      </div>

      <nav class="sidebar-nav">
        <router-link to="/admin" class="nav-item" :class="{ active: route.path === '/admin' }">
          <el-icon><Odometer /></el-icon>
          <span>总览</span>
        </router-link>
        <router-link to="/admin/users" class="nav-item" :class="{ active: route.path === '/admin/users' }">
          <el-icon><User /></el-icon>
          <span>用户管理</span>
        </router-link>
        <router-link to="/admin/config" class="nav-item" :class="{ active: route.path === '/admin/config' }">
          <el-icon><Setting /></el-icon>
          <span>参数配置</span>
        </router-link>
        <router-link to="/admin/export" class="nav-item" :class="{ active: route.path === '/admin/export' }">
          <el-icon><Download /></el-icon>
          <span>数据导出</span>
        </router-link>
        <router-link to="/admin/password" class="nav-item" :class="{ active: route.path === '/admin/password' }">
          <el-icon><Lock /></el-icon>
          <span>修改密码</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <div class="user-info">
          <el-icon><User /></el-icon>
          <span>{{ userStore.user?.username }}</span>
        </div>
        <el-button text type="danger" size="small" @click="handleLogout">
          <el-icon><SwitchButton /></el-icon> 退出
        </el-button>
      </div>
    </aside>

    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

async function handleLogout() {
  await userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.admin-layout { display: flex; min-height: 100vh; }

.sidebar {
  width: 240px; background: #1e1b4b; color: white;
  display: flex; flex-direction: column; flex-shrink: 0;
}

.sidebar-header {
  padding: 24px; display: flex; align-items: center; gap: 12px;
  border-bottom: 1px solid rgba(255,255,255,0.1);
}
.sidebar-header h1 { font-size: 18px; font-weight: 700; }

.sidebar-nav { flex: 1; padding: 16px 12px; display: flex; flex-direction: column; gap: 4px; }

.nav-item {
  display: flex; align-items: center; gap: 10px;
  padding: 12px 16px; border-radius: 10px;
  color: rgba(255,255,255,0.7); text-decoration: none;
  font-size: 14px; font-weight: 500;
  transition: all 0.2s ease;
}
.nav-item:hover { background: rgba(255,255,255,0.08); color: white; }
.nav-item.active { background: rgba(79,70,229,0.3); color: white; }

.sidebar-footer {
  padding: 16px 20px; border-top: 1px solid rgba(255,255,255,0.1);
  display: flex; justify-content: space-between; align-items: center;
}
.user-info { display: flex; align-items: center; gap: 8px; font-size: 13px; color: rgba(255,255,255,0.7); }

.main-content { flex: 1; padding: 32px; overflow-y: auto; background: var(--bg-color); }
</style>
