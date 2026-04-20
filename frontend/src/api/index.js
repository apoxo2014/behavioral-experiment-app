import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  withCredentials: true,
})

// 响应拦截器
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    // 不在拦截器中做路由跳转，避免循环
    // 由路由守卫统一处理认证状态
    return Promise.reject(error.response?.data || error)
  }
)

export default api
