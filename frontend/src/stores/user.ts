import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { User, UserLogin, UserCreate } from '@/types'
import { authApi } from '@/services/api'

export const useUserStore = defineStore('user', () => {
  // 状态
  const user = ref<User | null>(null)
  const token = ref<string | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  // 计算属性
  const isAuthenticated = computed(() => !!token.value && !!user.value)

  // 初始化：从localStorage恢复状态
  function init() {
    const savedToken = localStorage.getItem('token')
    const savedUser = localStorage.getItem('user')

    if (savedToken) {
      token.value = savedToken
    }
    if (savedUser) {
      try {
        user.value = JSON.parse(savedUser)
      } catch {
        localStorage.removeItem('user')
      }
    }
  }

  // 登录
  async function login(credentials: UserLogin) {
    try {
      loading.value = true
      error.value = null

      const response = await authApi.login(credentials)

      // 保存到状态
      token.value = response.access_token
      user.value = response.user

      // 保存到localStorage
      localStorage.setItem('token', response.access_token)
      localStorage.setItem('user', JSON.stringify(response.user))

      return response
    } catch (err: any) {
      error.value = err.response?.data?.detail || '登录失败'
      throw error.value
    } finally {
      loading.value = false
    }
  }

  // 注册
  async function register(userData: UserCreate) {
    try {
      loading.value = true
      error.value = null

      const response = await authApi.register(userData)

      // 保存到状态
      token.value = response.access_token
      user.value = response.user

      // 保存到localStorage
      localStorage.setItem('token', response.access_token)
      localStorage.setItem('user', JSON.stringify(response.user))

      return response
    } catch (err: any) {
      error.value = err.response?.data?.detail || '注册失败'
      throw error.value
    } finally {
      loading.value = false
    }
  }

  // 登出
  function logout() {
    // 清除状态
    user.value = null
    token.value = null

    // 清除localStorage
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  // 获取当前用户信息
  async function fetchCurrentUser() {
    try {
      loading.value = true
      error.value = null

      const currentUser = await authApi.getCurrentUser()
      user.value = currentUser

      // 更新localStorage
      localStorage.setItem('user', JSON.stringify(currentUser))
    } catch (err: any) {
      error.value = err.response?.data?.detail || '获取用户信息失败'
      // 如果获取失败，可能token已过期，执行登出
      if (err.response?.status === 401) {
        logout()
      }
      throw error.value
    } finally {
      loading.value = false
    }
  }

  // 更新用户信息
  function updateUser(userData: Partial<User>) {
    if (user.value) {
      user.value = { ...user.value, ...userData }
      localStorage.setItem('user', JSON.stringify(user.value))
    }
  }

  return {
    user,
    token,
    loading,
    error,
    isAuthenticated,
    init,
    login,
    register,
    logout,
    fetchCurrentUser,
    updateUser
  }
})