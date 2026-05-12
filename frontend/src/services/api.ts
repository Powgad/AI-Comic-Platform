import axios from 'axios'
import type {
  User,
  UserCreate,
  UserLogin,
  TokenResponse,
  Project,
  ProjectCreate,
  ProjectUpdate,
  Task,
  TaskCreate,
  ChatMessage,
  ChatRequest,
  ChatResponse
} from '@/types'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token过期，清除本地存储
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// 认证API
export const authApi = {
  async register(data: UserCreate): Promise<TokenResponse> {
    const response = await api.post<TokenResponse>('/api/v1/auth/register', data)
    return response.data
  },

  async login(data: UserLogin): Promise<TokenResponse> {
    const response = await api.post<TokenResponse>('/api/v1/auth/login', data)
    return response.data
  },

  async getCurrentUser(): Promise<User> {
    const response = await api.get<User>('/api/v1/auth/me')
    return response.data
  }
}

// 项目API
export const projectApi = {
  async getProjects(params?: {
    skip?: number
    limit?: number
    status?: string
  }): Promise<Project[]> {
    const response = await api.get<Project[]>('/api/v1/projects', { params })
    return response.data
  },

  async getProject(id: number): Promise<Project> {
    const response = await api.get<Project>(`/api/v1/projects/${id}`)
    return response.data
  },

  async createProject(data: ProjectCreate): Promise<Project> {
    const response = await api.post<Project>('/api/v1/projects', data)
    return response.data
  },

  async updateProject(id: number, data: ProjectUpdate): Promise<Project> {
    const response = await api.put<Project>(`/api/v1/projects/${id}`, data)
    return response.data
  },

  async deleteProject(id: number): Promise<void> {
    await api.delete(`/api/v1/projects/${id}`)
  }
}

// 任务API
export const taskApi = {
  async createTask(data: TaskCreate): Promise<Task> {
    const response = await api.post<Task>('/api/v1/projects/tasks', data)
    return response.data
  },

  async updateTask(id: number, data: Partial<Task>): Promise<Task> {
    const response = await api.put<Task>(`/api/v1/projects/tasks/${id}`, data)
    return response.data
  }
}

// AI功能API
export const aiApi = {
  async generateStoryboard(projectId: number, style = '现代漫画'): Promise<Task> {
    const response = await api.post<Task>(
      `/api/v1/projects/${projectId}/generate-storyboard`,
      {},
      { params: { style } }
    )
    return response.data
  },

  async chatWithAi(projectId: number, message: string): Promise<ChatResponse> {
    const response = await api.post<ChatResponse>(
      `/api/v1/projects/${projectId}/chat`,
      { project_id: projectId, message }
    )
    return response.data
  },

  async getChatHistory(projectId: number, limit = 50): Promise<ChatMessage[]> {
    const response = await api.get<ChatMessage[]>(
      `/api/v1/projects/${projectId}/chat`,
      { params: { limit } }
    )
    return response.data
  }
}

export default api