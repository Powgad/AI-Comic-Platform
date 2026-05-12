<template>
  <div class="login-container">
    <el-card class="login-card">
      <template #header>
        <h2>AI漫剧创作平台</h2>
        <p>登录您的账户</p>
      </template>

      <el-form :model="form" :rules="rules" ref="formRef" @submit.prevent="handleLogin">
        <el-form-item prop="email">
          <el-input
            v-model="form.email"
            type="email"
            placeholder="请输入邮箱"
            :prefix-icon="Message"
          />
        </el-form-item>

        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码"
            show-password
            :prefix-icon="Lock"
          />
        </el-form-item>

        <el-button
          type="primary"
          native-type="submit"
          :loading="userStore.loading"
          class="submit-button"
        >
          登录
        </el-button>

        <div class="links">
          <router-link to="/register">还没有账户？立即注册</router-link>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Message, Lock } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import type { UserLogin } from '@/types'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const formRef = ref()

const form = reactive<UserLogin>({
  email: '',
  password: ''
})

const rules = {
  email: [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ]
}

const handleLogin = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid: boolean) => {
    if (valid) {
      try {
        await userStore.login(form)
        ElMessage.success('登录成功')

        // 跳转到目标页面或首页
        const redirect = (route.query.redirect as string) || '/'
        router.push(redirect)
      } catch (error: any) {
        ElMessage.error(error || '登录失败，请检查邮箱和密码')
      }
    }
  })
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-card {
  width: 400px;
  margin: 20px;
}

.login-card :deep(.el-card__header) {
  text-align: center;
  padding: 30px 20px 10px;
}

.login-card h2 {
  margin: 0 0 10px;
  color: #333;
  font-size: 24px;
}

.login-card p {
  margin: 0;
  color: #666;
  font-size: 14px;
}

.submit-button {
  width: 100%;
  margin-top: 20px;
  padding: 12px;
  font-size: 16px;
}

.links {
  margin-top: 20px;
  text-align: center;
}

.links a {
  color: #409eff;
  text-decoration: none;
  font-size: 14px;
}

.links a:hover {
  text-decoration: underline;
}
</style>