<template>
  <div class="dashboard">
    <header class="dashboard-header">
      <div class="header-left">
        <h1>AI漫剧创作平台</h1>
        <span class="user-info">欢迎, {{ userStore.user?.username }}</span>
      </div>
      <div class="header-right">
        <el-button type="primary" @click="showCreateDialog = true">
          <el-icon><Plus /></el-icon>
          新建项目
        </el-button>
        <el-button @click="handleLogout">退出登录</el-button>
      </div>
    </header>

    <main class="dashboard-main">
      <div class="stats-cards">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon primary">
              <el-icon><Folder /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ projectStore.projects.length }}</div>
              <div class="stat-label">总项目</div>
            </div>
          </div>
        </el-card>

        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon success">
              <el-icon><Loading /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ projectStore.activeProjects.length }}</div>
              <div class="stat-label">进行中</div>
            </div>
          </div>
        </el-card>

        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon warning">
              <el-icon><CircleCheck /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ projectStore.completedProjects.length }}</div>
              <div class="stat-label">已完成</div>
            </div>
          </div>
        </el-card>
      </div>

      <el-card class="projects-card">
        <template #header>
          <div class="projects-header">
            <h3>我的项目</h3>
            <div class="filter-buttons">
              <el-button
                :type="activeTab === 'all' ? 'primary' : ''"
                size="small"
                @click="activeTab = 'all'"
              >
                全部
              </el-button>
              <el-button
                :type="activeTab === 'active' ? 'primary' : ''"
                size="small"
                @click="activeTab = 'active'"
              >
                进行中
              </el-button>
              <el-button
                :type="activeTab === 'completed' ? 'primary' : ''"
                size="small"
                @click="activeTab = 'completed'"
              >
                已完成
              </el-button>
            </div>
          </div>
        </template>

        <div v-loading="projectStore.loading" class="projects-list">
          <div
            v-for="project in filteredProjects"
            :key="project.id"
            class="project-item"
            @click="openProject(project.id)"
          >
            <div class="project-cover">
              <img v-if="project.cover_image_url" :src="project.cover_image_url" />
              <div v-else class="default-cover">{{ project.title[0] }}</div>
            </div>
            <div class="project-info">
              <h4 class="project-title">{{ project.title }}</h4>
              <p class="project-description">{{ project.description || '暂无描述' }}</p>
              <div class="project-meta">
                <el-tag size="small">{{ project.status }}</el-tag>
                <span class="project-date">{{ formatDate(project.created_at) }}</span>
              </div>
            </div>
          </div>

          <el-empty v-if="filteredProjects.length === 0" description="暂无项目" />
        </div>
      </el-card>
    </main>

    <!-- 创建项目对话框 -->
    <el-dialog
      v-model="showCreateDialog"
      title="创建新项目"
      width="600px"
    >
      <el-form :model="newProject" :rules="projectRules" ref="projectFormRef">
        <el-form-item label="项目名称" prop="title">
          <el-input v-model="newProject.title" placeholder="请输入项目名称" />
        </el-form-item>

        <el-form-item label="项目描述">
          <el-input
            v-model="newProject.description"
            type="textarea"
            :rows="3"
            placeholder="请输入项目描述"
          />
        </el-form-item>

        <el-form-item label="漫剧类型">
          <el-select v-model="newProject.genre" placeholder="请选择类型">
            <el-option label="现代都市" value="modern_city" />
            <el-option label="古风仙侠" value="ancient_fantasy" />
            <el-option label="科幻未来" value="scifi" />
            <el-option label="校园青春" value="school" />
            <el-option label="奇幻冒险" value="fantasy" />
          </el-select>
        </el-form-item>

        <el-form-item label="小说内容">
          <el-input
            v-model="newProject.novel_content"
            type="textarea"
            :rows="8"
            placeholder="粘贴您的小说内容，AI将为您生成分镜..."
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreateProject" :loading="projectStore.loading">
          创建
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus, Folder, Loading, CircleCheck } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { useProjectStore } from '@/stores/project'
import type { ProjectCreate } from '@/types'

const router = useRouter()
const userStore = useUserStore()
const projectStore = useProjectStore()
const projectFormRef = ref()

const activeTab = ref('all')
const showCreateDialog = ref(false)

const newProject = reactive<ProjectCreate>({
  title: '',
  description: '',
  genre: '',
  novel_content: ''
})

const projectRules = {
  title: [
    { required: true, message: '请输入项目名称', trigger: 'blur' }
  ]
}

const filteredProjects = computed(() => {
  switch (activeTab.value) {
    case 'active':
      return projectStore.activeProjects
    case 'completed':
      return projectStore.completedProjects
    default:
      return projectStore.projects
  }
})

onMounted(async () => {
  try {
    await projectStore.fetchProjects()
  } catch (error) {
    ElMessage.error('加载项目列表失败')
  }
})

const openProject = (id: number) => {
  router.push(`/project/${id}`)
}

const handleCreateProject = async () => {
  if (!projectFormRef.value) return

  await projectFormRef.value.validate(async (valid: boolean) => {
    if (valid) {
      try {
        await projectStore.createProject(newProject)
        ElMessage.success('项目创建成功')
        showCreateDialog.value = false

        // 重置表单
        Object.assign(newProject, {
          title: '',
          description: '',
          genre: '',
          novel_content: ''
        })
      } catch (error: any) {
        ElMessage.error(error || '创建项目失败')
      }
    }
  })
}

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}

const formatDate = (dateString: string) => {
  const date = new Date(dateString)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))

  if (days === 0) return '今天'
  if (days === 1) return '昨天'
  if (days < 7) return `${days}天前`
  if (days < 30) return `${Math.floor(days / 7)}周前`
  return date.toLocaleDateString('zh-CN')
}
</script>

<style scoped>
.dashboard {
  min-height: 100vh;
  background-color: #f5f5f5;
}

.dashboard-header {
  background: white;
  padding: 16px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-left h1 {
  margin: 0;
  font-size: 20px;
  color: #333;
}

.user-info {
  color: #666;
  font-size: 14px;
}

.header-right {
  display: flex;
  gap: 12px;
}

.dashboard-main {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  cursor: default;
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.stat-icon.primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.stat-icon.success {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
}

.stat-icon.warning {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: white;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #333;
}

.stat-label {
  color: #666;
  font-size: 14px;
  margin-top: 4px;
}

.projects-card {
  margin-top: 24px;
}

.projects-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.projects-header h3 {
  margin: 0;
  color: #333;
}

.filter-buttons {
  display: flex;
  gap: 8px;
}

.projects-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
  padding: 20px 0;
}

.project-item {
  display: flex;
  flex-direction: column;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  padding: 16px;
  cursor: pointer;
  transition: all 0.3s;
  background: white;
}

.project-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  transform: translateY(-2px);
}

.project-cover {
  width: 100%;
  height: 160px;
  border-radius: 8px;
  overflow: hidden;
  margin-bottom: 12px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.project-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.default-cover {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 48px;
  font-weight: bold;
  color: white;
}

.project-info {
  flex: 1;
}

.project-title {
  margin: 0 0 8px;
  font-size: 16px;
  color: #333;
}

.project-description {
  margin: 0 0 12px;
  color: #666;
  font-size: 14px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.project-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
}

.project-date {
  color: #999;
}
</style>