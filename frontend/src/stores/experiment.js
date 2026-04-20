import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

export const useExperimentStore = defineStore('experiment', () => {
  const progress = ref(null)
  const result = ref(null)
  const loading = ref(false)

  async function fetchProgress() {
    try {
      loading.value = true
      const res = await api.get('/experiment/progress')
      if (res.success) {
        progress.value = res.progress
        result.value = res.result
      }
    } catch {
      progress.value = null
    } finally {
      loading.value = false
    }
  }

  async function agreeConsent() {
    const res = await api.post('/experiment/consent')
    if (res.success) {
      progress.value = res.progress
    }
    return res
  }

  async function advanceStage(targetStage) {
    const res = await api.post('/experiment/advance-stage', { targetStage })
    if (res.success) {
      progress.value = res.progress
    }
    return res
  }

  return {
    progress,
    result,
    loading,
    fetchProgress,
    agreeConsent,
    advanceStage,
  }
})
