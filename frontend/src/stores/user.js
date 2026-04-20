import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api'

export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const loading = ref(false)

  const isLoggedIn = computed(() => !!user.value)
  const isAdmin = computed(() => user.value?.role === 'admin')
  const isSubject = computed(() => user.value?.role === 'subject')
  const isFirstLogin = computed(() => user.value?.isFirstLogin === true)

  async function fetchUser() {
    try {
      loading.value = true
      const res = await api.get('/auth/me')
      if (res.success) {
        user.value = res.user
      }
    } catch {
      user.value = null
    } finally {
      loading.value = false
    }
  }

  async function login(username, password) {
    const res = await api.post('/auth/login', { username, password })
    if (res.success) {
      user.value = res.user
    }
    return res
  }

  async function logout() {
    await api.post('/auth/logout')
    user.value = null
  }

  async function firstLoginSetup(newPassword, realName) {
    const res = await api.post('/auth/first-login', { newPassword, realName })
    if (res.success) {
      user.value = res.user
    }
    return res
  }

  function clearUser() {
    user.value = null
  }

  return {
    user,
    loading,
    isLoggedIn,
    isAdmin,
    isSubject,
    isFirstLogin,
    fetchUser,
    login,
    logout,
    firstLoginSetup,
    clearUser,
  }
})
