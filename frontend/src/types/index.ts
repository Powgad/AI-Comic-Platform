// 用户相关类型
export interface User {
  id: number
  email: string
  username: string
  full_name?: string
  avatar_url?: string
  is_active: boolean
  is_verified: boolean
  created_at: string
}

export interface UserCreate {
  email: string
  username: string
  password: string
  full_name?: string
}

export interface UserLogin {
  email: string
  password: string
}

// 认证相关类型
export interface TokenResponse {
  access_token: string
  token_type: string
  user: User
}

// 项目相关类型
export interface Project {
  id: number
  user_id: number
  title: string
  description?: string
  cover_image_url?: string
  status: string
  genre?: string
  novel_content?: string
  novel_file_url?: string
  created_at: string
  updated_at?: string
}

export interface ProjectCreate {
  title: string
  description?: string
  genre?: string
  novel_content?: string
}

export interface ProjectUpdate {
  title?: string
  description?: string
  genre?: string
  status?: string
  novel_content?: string
}

// 任务相关类型
export interface Task {
  id: number
  project_id: number
  title: string
  description?: string
  task_type: string
  status: string
  input_data?: string
  output_data?: string
  error_message?: string
  created_at: string
  updated_at?: string
}

export interface TaskCreate {
  project_id: number
  title: string
  description?: string
  task_type?: string
}

// 聊天相关类型
export interface ChatMessage {
  id: number
  project_id: number
  role: 'user' | 'assistant' | 'system'
  content: string
  metadata?: string
  created_at: string
}

export interface ChatRequest {
  project_id: number
  message: string
}

export interface ChatResponse {
  response: string
  messages: ChatMessage[]
}

// API响应类型
export interface ApiResponse<T> {
  data: T
  message?: string
}

export interface ApiError {
  detail: string
  error_code?: string
}