import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { Project, ProjectCreate, ProjectUpdate, Task, ChatMessage } from '@/types'
import { projectApi, aiApi } from '@/services/api'

export const useProjectStore = defineStore('project', () => {
  // 状态
  const projects = ref<Project[]>([])
  const currentProject = ref<Project | null>(null)
  const tasks = ref<Task[]>([])
  const chatMessages = ref<ChatMessage[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  // 计算属性
  const activeProjects = computed(() =>
    projects.value.filter(p => p.status === 'active')
  )
  const draftProjects = computed(() =>
    projects.value.filter(p => p.status === 'draft')
  )
  const completedProjects = computed(() =>
    projects.value.filter(p => p.status === 'completed')
  )

  // 获取项目列表
  async function fetchProjects(params?: {
    skip?: number
    limit?: number
    status?: string
  }) {
    try {
      loading.value = true
      error.value = null

      const data = await projectApi.getProjects(params)
      projects.value = data

      return data
    } catch (err: any) {
      error.value = err.response?.data?.detail || '获取项目列表失败'
      throw error.value
    } finally {
      loading.value = false
    }
  }

  // 获取单个项目
  async function fetchProject(id: number) {
    try {
      loading.value = true
      error.value = null

      const project = await projectApi.getProject(id)
      currentProject.value = project

      return project
    } catch (err: any) {
      error.value = err.response?.data?.detail || '获取项目详情失败'
      throw error.value
    } finally {
      loading.value = false
    }
  }

  // 创建项目
  async function createProject(data: ProjectCreate) {
    try {
      loading.value = true
      error.value = null

      const project = await projectApi.createProject(data)

      // 添加到项目列表
      projects.value.unshift(project)

      return project
    } catch (err: any) {
      error.value = err.response?.data?.detail || '创建项目失败'
      throw error.value
    } finally {
      loading.value = false
    }
  }

  // 更新项目
  async function updateProject(id: number, data: ProjectUpdate) {
    try {
      loading.value = true
      error.value = null

      const updatedProject = await projectApi.updateProject(id, data)

      // 更新项目列表中的项目
      const index = projects.value.findIndex(p => p.id === id)
      if (index !== -1) {
        projects.value[index] = updatedProject
      }

      // 如果是当前项目，也更新当前项目
      if (currentProject.value?.id === id) {
        currentProject.value = updatedProject
      }

      return updatedProject
    } catch (err: any) {
      error.value = err.response?.data?.detail || '更新项目失败'
      throw error.value
    } finally {
      loading.value = false
    }
  }

  // 删除项目
  async function deleteProject(id: number) {
    try {
      loading.value = true
      error.value = null

      await projectApi.deleteProject(id)

      // 从项目列表中移除
      projects.value = projects.value.filter(p => p.id !== id)

      // 如果删除的是当前项目，清除当前项目
      if (currentProject.value?.id === id) {
        currentProject.value = null
      }
    } catch (err: any) {
      error.value = err.response?.data?.detail || '删除项目失败'
      throw error.value
    } finally {
      loading.value = false
    }
  }

  // 清除当前项目
  function clearCurrentProject() {
    currentProject.value = null
    tasks.value = []
    chatMessages.value = []
  }

  // AI生成分镜
  async function generateStoryboard(style = '现代漫画') {
    if (!currentProject.value) {
      throw new Error('没有选择项目')
    }

    try {
      loading.value = true
      error.value = null

      const task = await aiApi.generateStoryboard(currentProject.value.id, style)
      tasks.value.unshift(task)

      return task
    } catch (err: any) {
      error.value = err.response?.data?.detail || '生成分镜失败'
      throw error.value
    } finally {
      loading.value = false
    }
  }

  // AI对话
  async function chatWithAi(message: string) {
    if (!currentProject.value) {
      throw new Error('没有选择项目')
    }

    try {
      loading.value = true
      error.value = null

      const response = await aiApi.chatWithAi(currentProject.value.id, message)

      // 添加新消息到聊天记录
      chatMessages.value.push(...response.messages)

      return response
    } catch (err: any) {
      error.value = err.response?.data?.detail || 'AI对话失败'
      throw error.value
    } finally {
      loading.value = false
    }
  }

  // 获取聊天历史
  async function fetchChatHistory(limit = 50) {
    if (!currentProject.value) {
      throw new Error('没有选择项目')
    }

    try {
      loading.value = true
      error.value = null

      const messages = await aiApi.getChatHistory(currentProject.value.id, limit)
      chatMessages.value = messages

      return messages
    } catch (err: any) {
      error.value = err.response?.data?.detail || '获取聊天历史失败'
      throw error.value
    } finally {
      loading.value = false
    }
  }

  return {
    projects,
    currentProject,
    tasks,
    chatMessages,
    loading,
    error,
    activeProjects,
    draftProjects,
    completedProjects,
    fetchProjects,
    fetchProject,
    createProject,
    updateProject,
    deleteProject,
    clearCurrentProject,
    generateStoryboard,
    chatWithAi,
    fetchChatHistory
  }
})