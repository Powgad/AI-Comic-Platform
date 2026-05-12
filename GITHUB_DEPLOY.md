# GitHub 部署指南

本文档介绍如何使用 GitHub 免费托管部署 AI 漫剧创作平台。

## 部署架构

```
┌─────────────────┐
│   GitHub Pages  │ ← 前端 (免费)
│   (前端静态文件)  │
└────────┬────────┘
         │ API 请求
         ↓
┌─────────────────┐
│   Railway /     │ ← 后端 (免费套餐)
│   Render        │
│   (API 服务)     │
└─────────────────┘
```

## 方案一：前端部署到 GitHub Pages + 后端部署到 Railway（推荐）

### 1. 创建 GitHub 仓库

```bash
# 初始化 git 仓库
git init
git add .
git commit -m "Initial commit"

# 关联远程仓库（替换为你的仓库地址）
git remote add origin https://github.com/your-username/ai-comic-platform.git
git branch -M main
git push -u origin main
```

### 2. 配置前端部署到 GitHub Pages

#### 步骤 1：启用 GitHub Pages

1. 进入 GitHub 仓库设置
2. 选择 **Pages** 选项
3. 在 **Build and deployment** 下选择 **GitHub Actions**
4. 点击 **Save**

#### 步骤 2：配置环境变量

1. 进入仓库 **Settings** → **Secrets and variables** → **Actions**
2. 添加以下 Secret：

| 名称 | 说明 | 示例值 |
|------|------|--------|
| `API_URL` | 后端 API 地址 | `https://ai-comic-backend.up.railway.app` |

#### 步骤 3：修改 Vite 配置

编辑 `frontend/vite.config.pages.ts`，修改 `base` 为你的仓库名：

```typescript
export default defineConfig({
  base: '/ai-comic-platform/',  // 改为你的仓库名
  // ... 其他配置
})
```

#### 步骤 4：更新 package.json

```json
{
  "scripts": {
    "build": "vue-tsc && vite build",
    "build:pages": "vue-tsc && vite build --config vite.config.pages.ts"
  }
}
```

### 3. 部署后端到 Railway

#### 方式 A：通过 Railway CLI（推荐）

```bash
# 1. 安装 Railway CLI
npm install -g @railway/cli

# 2. 登录 Railway
railway login

# 3. 初始化项目
cd backend
railway init

# 4. 添加服务
railway add

# 5. 部署
railway up
```

#### 方式 B：通过 Railway 网站

1. 访问 [railway.app](https://railway.app)
2. 登录 GitHub 账号
3. 点击 **New Project** → **Deploy from GitHub repo**
4. 选择你的仓库
5. Railway 会自动检测并配置

#### 配置环境变量

在 Railway 项目设置中添加以下变量：

| 变量名 | 说明 | 必须 |
|--------|------|------|
| `DATABASE_URL` | 数据库连接字符串 | Railway 自动创建 |
| `REDIS_URL` | Redis 连接字符串 | Railway 自动创建 |
| `SECRET_KEY` | 应用密钥 | 是，生成一个随机值 |
| `JWT_SECRET_KEY` | JWT 密钥 | 是，生成一个随机值 |
| `ANTHROPIC_API_KEY` | Claude API 密钥 | **是** |
| `DEBUG` | 调试模式 | False |

生成密钥命令：
```bash
openssl rand -hex 32
```

### 4. 获取后端 URL

部署完成后，在 Railway 项目中复制后端服务的 URL，例如：
```
https://ai-comic-backend.up.railway.app
```

### 5. 配置 GitHub Actions

在 GitHub 仓库中添加 `API_URL` Secret：

1. Settings → Secrets and variables → Actions
2. New repository secret
3. Name: `API_URL`
4. Value: `https://ai-comic-backend.up.railway.app`

### 6. 推送代码触发部署

```bash
git add .
git commit -m "Update deployment config"
git push
```

GitHub Actions 会自动：
1. 构建前端
2. 部署到 GitHub Pages
3. Railway 也会自动检测并部署后端

### 7. 访问应用

前端地址：`https://your-username.github.io/ai-comic-platform/`
后端地址：`https://ai-comic-backend.up.railway.app`

---

## 方案二：前端 GitHub Pages + 后端 Render

### 1. 部署后端到 Render

1. 访问 [render.com](https://render.com)
2. 登录 GitHub 账号
3. 点击 **New** → **Web Service**
4. 连接你的 GitHub 仓库

### 2. 配置 Web Service

| 配置项 | 值 |
|--------|-----|
| Name | `ai-comic-backend` |
| Environment | `Python 3` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn src.main:app --host 0.0.0.0 --port $PORT` |
| Instance Type | `Free` |

### 3. 添加数据库

1. 在 Render 中创建 PostgreSQL 数据库
2. 获取数据库连接字符串
3. 添加到环境变量 `DATABASE_URL`

### 4. 添加环境变量

在 Render Web Service 中添加：

| Key | Value |
|-----|-------|
| `DATABASE_URL` | PostgreSQL 连接字符串 |
| `REDIS_URL` | 如果需要 Redis |
| `SECRET_KEY` | 随机生成的密钥 |
| `JWT_SECRET_KEY` | 随机生成的密钥 |
| `ANTHROPIC_API_KEY` | 你的 Claude API 密钥 |
| `DEBUG` | `False` |

### 5. 获取 Render URL

部署完成后，复制你的 Render 服务 URL：
```
https://ai-comic-backend.onrender.com
```

### 6. 配置 GitHub Actions

在 GitHub Secrets 中添加 `API_URL` 为 Render URL。

---

## 方案三：全栈部署到 Railway

### 1. 创建 railway.yaml

在项目根目录创建 `railway.yaml`：

```yaml
services:
  # 前端
  - type: web
    name: ai-comic-frontend
    env: node
    buildCommand: cd frontend && npm install && npm run build
    startCommand: cd frontend && npm run preview
    plan: free
    envVars:
      - key: VITE_API_URL
        fromService:
          type: web
          name: ai-comic-backend
          property: url

  # 后端
  - type: web
    name: ai-comic-backend
    env: python
    buildCommand: cd backend && pip install -r requirements.txt
    startCommand: cd backend && uvicorn src.main:app --host 0.0.0.0 --port $PORT
    plan: free
    envVars:
      - key: DATABASE_URL
        fromDatabase:
          name: ai-comic-db
          property: connectionString
      - key: ANTHROPIC_API_KEY
        sync: false

  # 数据库
  - type: pserv
    name: ai-comic-db
    image: postgres:15-alpine
    plan: free
```

### 2. 推送到 Railway

```bash
railway up
```

---

## 免费套餐限制对比

| 平台 | 服务类型 | 免费额度 | 限制 |
|------|---------|---------|------|
| **GitHub Pages** | 静态托管 | 无限 | 每月 100GB 流量 |
| **Railway** | 全栈 | $5/月 | 自动休眠，冷启动慢 |
| **Render** | 全栈 | 750 小时/月 | 自动休眠，15分钟无请求后 |
| **Vercel** | 静态/前端 | 无限 | 每月 100GB 流量 |

---

## 常见问题

### Q1: GitHub Pages 404 错误？

**A:** 检查以下几点：
1. `base` 路径是否与仓库名一致
2. 路由模式是否使用 `createWebHistory()`
3. 构建产物是否在 `dist` 目录

### Q2: API 请求 CORS 错误？

**A:** 在后端添加你的 GitHub Pages 域名到 CORS 列表：

```python
# backend/src/core/config.py
CORS_ORIGINS = [
    "https://your-username.github.io",
    "http://localhost:5173"
]
```

### Q3: Railway 免费套餐会休眠？

**A:** 是的，免费套餐在 30 分钟无请求后会休眠。首次请求会有冷启动延迟（约 30-60 秒）。

可以使用 [uptimerobot.com](https://uptimerobot.com) 定时 ping 保持唤醒。

### Q4: 如何配置自定义域名？

**GitHub Pages:**
1. 在仓库 Settings → Pages 添加自定义域名
2. 在域名 DNS 中添加 CNAME 记录

**Railway:**
1. 在项目 Settings → Domains 添加域名
2. 添加 CNAME 记录指向 Railway 域名

---

## 监控和日志

### GitHub Pages

查看部署状态：仓库 Actions → 工作流运行记录

### Railway

```bash
# 查看日志
railway logs

# 查看特定服务日志
railway logs --service ai-comic-backend
```

### Render

在 Dashboard 中查看 Logs 标签页。

---

## 更新部署

只需推送代码到 `main` 分支即可自动触发部署：

```bash
git add .
git commit -m "Update app"
git push origin main
```

---

## 成本总结

| 项目 | 费用 |
|------|------|
| GitHub Pages | 免费 |
| Railway | $5/月（或使用免费额度） |
| Render | 免费（750 小时/月） |
| Claude API | 按使用量计费 |
| 域名（可选） | ￥50-100/年 |

**最低总成本：0 元/月**（全部使用免费服务）
