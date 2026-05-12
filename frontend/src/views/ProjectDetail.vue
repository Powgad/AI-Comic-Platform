<template>
  <div class="project-detail">
    <header class="project-header">
      <div class="header-left">
        <el-button @click="goBack" :icon="ArrowLeft">返回</el-button>
        <h1>{{ projectStore.currentProject?.title }}</h1>
        <el-tag>{{ projectStore.currentProject?.status }}</el-tag>
      </div>
      <div class="header-right">
        <el-button type="primary" :icon="MagicStick" @click="generateStoryboard">
          AI生成分镜
        </el-button>
      </div>
    </header>

    <main class="project-main">
      <div class="content-sections">
        <!-- AI对话区域 -->
        <el-card class="chat-section">
          <template #header>
            <h3>AI创作助手</h3>
          </template>

          <div class="chat-messages" ref="chatContainer">
            <div
              v-for="message in projectStore.chatMessages"
              :key="message.id"
              :class="['message', message.role]"
            >
              <div class="message-content">
                <div class="message-role">
                  {{ message.role === 'user' ? '你' : 'AI助手' }}
                </div>
                <div class="message-text">{{ message.content }}</div>
              </div>
            </div>

            <el-empty v-if="projectStore.chatMessages.length === 0" description="开始与AI助手对话吧" />
          </div>

          <div class="chat-input">
            <el-input
              v-model="chatMessage"
              type="textarea"
              :rows="3"
              placeholder="描述你想要的画面，或者询问创作建议..."
              @keydown.enter.exact="sendMessage"
            />
            <el-button
              type="primary"
              @click="sendMessage"
              :loading="projectStore.loading"
              :disabled="!chatMessage.trim()"
            >
              发送
            </el-button>
          </div>
        </el-card>

        <!-- 项目信息区域 -->
        <el-card class="info-section">
          <template #header>
            <h3>项目信息</h3>
          </template>

          <el-descriptions :column="2" border>
            <el-descriptions-item label="项目名称">
              {{ projectStore.currentProject?.title }}
            </el-descriptions-item>
            <el-descriptions-item label="漫剧类型">
              {{ projectStore.currentProject?.genre || '未指定' }}
            </el-descriptions-item>
            <el-descriptions-item label="创建时间">
              {{ formatDate(projectStore.currentProject?.created_at) }}
            </el-descriptions-item>
            <el-descriptions-item label="更新时间">
              {{ formatDate(projectStore.currentProject?.updated_at) }}
            </el-descriptions-item>
            <el-descriptions-item label="项目描述" :span="2">
              {{ projectStore.currentProject?.description || '暂无描述' }}
            </el-descriptions-item>
          </el-descriptions>
        </el-card>

        <!-- 小说内容区域 -->
        <el-card class="novel-section">
          <template #header>
            <div class="section-header">
              <h3>小说内容</h3>
              <el-button size="small" @click="showEditNovel = true">编辑</el-button>
            </div>
          </template>

          <div class="novel-content">
            {{ projectStore.currentProject?.novel_content || '暂无内容' }}
          </div>
        </el-card>

        <!-- 任务列表区域 -->
        <el-card class="tasks-section">
          <template #header>
            <h3>任务列表</h3>
          </template>

          <div v-loading="projectStore.loading" class="tasks-list">
            <div
              v-for="task in projectStore.tasks"
              :key="task.id"
              class="task-item"
            >
              <div class="task-header">
                <h4 class="task-title">{{ task.title }}</h4>
                <el-tag :type="getTaskStatusType(task.status)" size="small">
                  {{ task.status }}
                </el-tag>
              </div>

              <p v-if="task.description" class="task-description">
                {{ task.description }}
              </p>

              <div v-if="task.output_data" class="task-output">
                <details>
                  <summary>查看输出结果</summary>
                  <pre>{{ task.output_data }}</pre>
                </details>
              </div>

              <div v-if="task.error_message" class="task-error">
                <el-icon><WarningIcon /></el-icon>
                {{ task.error_message }}
              </div>
            </div>

            <el-empty v-if="projectStore.tasks.length === 0" description="暂无任务" />
          </div>
        </el-card>
      </div>
    </main>

    <!-- 编辑小说对话框 -->
    <el-dialog
      v-model="showEditNovel"
      title="编辑小说内容"
      width="800px"
    >
      <el-input
        v-model="editedNovel"
        type="textarea"
        :rows="20"
        placeholder="输入或粘贴小说内容..."
      />

      <template #footer>
        <el-button @click="showEditNovel = false">取消</el-button>
        <el-button type="primary" @click="saveNovel" :loading="projectStore.loading">
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  ArrowLeft,
  MagicStick,
  Warning as WarningIcon
} from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { useProjectStore } from '@/stores/project'
import type { ProjectUpdate } from '@/types'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const projectStore = useProjectStore()

const chatContainer = ref()
const chatMessage = ref('')
const showEditNovel = ref(false)
const editedNovel = ref('')

const projectId = computed(() => parseInt(route.params.id as string))

onMounted(async () => {
  try {
    // 获取项目详情
    await projectStore.fetchProject(projectId.value)

    // 获取聊天历史
    await projectStore.fetchChatHistory()
  } catch (error) {
    ElMessage.error('加载项目失败')
    goBack()
  }
})

const goBack = () => {
  router.push('/')
}

const sendMessage = async () => {
  if (!chatMessage.value.trim()) return

  try {
    await projectStore.chatWithAi(chatMessage.value)
    chatMessage.value = ''

    // 滚动到底部
    await nextTick()
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  } catch (error: any) {
    ElMessage.error(error || '发送消息失败')
  }
}

const generateStoryboard = async () => {
  try {
    await projectStore.generateStoryboard()
    ElMessage.success('分镜生成任务已创建')
  } catch (error: any) {
    ElMessage.error(error || '生成分镜失败')
  }
}

const saveNovel = async () => {
  try {
    const updateData: ProjectUpdate = {
      novel_content: editedNovel.value
    }

    await projectStore.updateProject(projectId.value, updateData)
    ElMessage.success('小说内容已保存')
    showEditNovel.value = false
  } catch (error: any) {
    ElMessage.error(error || '保存失败')
  }
}

const getTaskStatusType = (status: string) => {
  switch (status) {
    case 'completed':
      return 'success'
    case 'failed':
      return 'danger'
    case 'in_progress':
      return 'warning'
    default:
      return 'info'
  }
}

const formatDate = (dateString: string | undefined) => {
  if (!dateString) return '未知'
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}
</script>

<style scoped>
.project-detail {
  min-height: 100vh;
  background-color: #f5f5f5;
}

.project-header {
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

.header-right {
  display: flex;
  gap: 12px;
}

.project-main {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.content-sections {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.chat-section {
  grid-column: 1 / -1;
  grid-row: 1;
}

.info-section {
  grid-column: 1;
  grid-row: 2;
}

.novel-section {
  grid-column: 1;
  grid-row: 3;
}

.tasks-section {
  grid-column: 2;
  grid-row: 2 / span 2;
}

.chat-messages {
  height: 400px;
  overflow-y: auto;
  padding: 16px;
  background: #f9f9f9;
  border-radius: 8px;
  margin-bottom: 16px;
}

.message {
  margin-bottom: 16px;
}

.message.user .message-content {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  margin-left: auto;
}

.message.assistant .message-content {
  background: white;
  color: #333;
  margin-right: auto;
}

.message-content {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 16px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.message-role {
  font-size: 12px;
  margin-bottom: 8px;
  opacity: 0.8;
}

.message-text {
  line-height: 1.5;
  white-space: pre-wrap;
}

.chat-input {
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

.chat-input .el-textarea {
  flex: 1;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.section-header h3 {
  margin: 0;
  color: #333;
}

.novel-content {
  padding: 16px;
  background: #f9f9f9;
  border-radius: 8px;
  line-height: 1.8;
  color: #666;
  max-height: 300px;
  overflow-y: auto;
}

.tasks-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.task-item {
  padding: 16px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  background: white;
}

.task-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.task-title {
  margin: 0;
  font-size: 16px;
  color: #333;
}

.task-description {
  margin: 8px 0;
  color: #666;
  font-size: 14px;
}

.task-output {
  margin-top: 12px;
  padding: 12px;
  background: #f0f9ff;
  border-radius: 6px;
}

.task-output details summary {
  cursor: pointer;
  font-weight: 500;
  color: #1890ff;
}

.task-output pre {
  margin: 12px 0 0;
  padding: 12px;
  background: white;
  border-radius: 4px;
  overflow-x: auto;
}

.task-error {
  margin-top: 12px;
  padding: 12px;
  background: #fff2f0;
  border-radius: 6px;
  color: #ff4d4f;
  display: flex;
  align-items: center;
  gap: 8px;
}

@media (max-width: 1024px) {
  .content-sections {
    grid-template-columns: 1fr;
  }

  .chat-section,
  .info-section,
  .novel-section,
  .tasks-section {
    grid-column: 1;
    grid-row: auto;
  }
}
</style>