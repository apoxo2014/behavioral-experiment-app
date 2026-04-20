import { createRouter, createWebHashHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { guest: true },
  },
  {
    path: '/first-login',
    name: 'FirstLogin',
    component: () => import('@/views/FirstLogin.vue'),
    meta: { requiresAuth: true },
  },
  // 被试端路由
  {
    path: '/',
    name: 'ExperimentHub',
    component: () => import('@/views/experiment/ExperimentHub.vue'),
    meta: { requiresAuth: true, role: 'subject' },
  },
  {
    path: '/consent',
    name: 'Consent',
    component: () => import('@/views/experiment/Consent.vue'),
    meta: { requiresAuth: true, role: 'subject' },
  },
  {
    path: '/exp1',
    name: 'Experiment1',
    component: () => import('@/views/experiment/Experiment1.vue'),
    meta: { requiresAuth: true, role: 'subject' },
  },
  {
    path: '/exp2',
    name: 'Experiment2',
    component: () => import('@/views/experiment/Experiment2.vue'),
    meta: { requiresAuth: true, role: 'subject' },
  },
  {
    path: '/exp3',
    name: 'Experiment3',
    component: () => import('@/views/experiment/Experiment3.vue'),
    meta: { requiresAuth: true, role: 'subject' },
  },
  {
    path: '/result',
    name: 'FinalResult',
    component: () => import('@/views/experiment/FinalResult.vue'),
    meta: { requiresAuth: true, role: 'subject' },
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/experiment/Profile.vue'),
    meta: { requiresAuth: true, role: 'subject' },
  },
  // 管理员路由
  {
    path: '/admin',
    name: 'AdminLayout',
    component: () => import('@/views/admin/AdminLayout.vue'),
    meta: { requiresAuth: true, role: 'admin' },
    children: [
      {
        path: '',
        name: 'AdminDashboard',
        component: () => import('@/views/admin/Dashboard.vue'),
      },
      {
        path: 'users',
        name: 'AdminUsers',
        component: () => import('@/views/admin/Users.vue'),
      },
      {
        path: 'config',
        name: 'AdminConfig',
        component: () => import('@/views/admin/Config.vue'),
      },
      {
        path: 'export',
        name: 'AdminExport',
        component: () => import('@/views/admin/Export.vue'),
      },
      {
        path: 'password',
        name: 'AdminPassword',
        component: () => import('@/views/admin/ChangePassword.vue'),
      },
    ],
  },
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
})

// 标记是否已初始化用户信息
let userInitialized = false

router.beforeEach(async (to, from, next) => {
  const userStore = useUserStore()

  // 只在首次导航时尝试获取用户信息
  if (!userInitialized) {
    userInitialized = true
    try {
      await userStore.fetchUser()
    } catch {
      // 未登录，忽略错误
    }
  }

  // 访客页面（登录页）
  if (to.meta.guest) {
    if (userStore.isLoggedIn) {
      if (userStore.isAdmin) {
        return next('/admin')
      }
      if (userStore.isFirstLogin) {
        return next('/first-login')
      }
      return next('/')
    }
    return next()
  }

  // 需要登录的页面
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    return next('/login')
  }

  // 首次登录强制跳转
  if (userStore.isLoggedIn && userStore.isFirstLogin && to.name !== 'FirstLogin') {
    return next('/first-login')
  }

  // 角色检查
  if (to.meta.role) {
    if (to.meta.role === 'admin' && !userStore.isAdmin) {
      return next('/')
    }
    if (to.meta.role === 'subject' && userStore.isAdmin) {
      return next('/admin')
    }
  }

  next()
})

export default router
