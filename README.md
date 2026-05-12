# AI漫剧创作平台

一个基于人工智能技术的漫剧（漫画故事）创作平台。

## 🚀 快速开始

### 前置要求
- Docker 和 Docker Compose
- Node.js 18+
- Python 3.11+

### 一键启动

```bash
# 克隆项目
git clone <repository-url>
cd ai-comic-platform    

# 使用Docker快速启动
./scripts/start.sh
、
# 或在Windows上
powershell .\scripts\start.ps1
```

### 手动启动

#### 后端
```bash
cd backend
pip install -r requirements.txt
python src/main.py
```

#### 前端
```bash
cd frontend
npm install
npm run dev
```

## 📁 项目结构

```
ai-comic-platform/
├── frontend/           # Vue3前端
│   ├── src/
│   │   ├── components/  # Vue组件
│   │   ├── views/      # 页面组件
│   │   ├── services/   # API服务
│   │   ├── stores/     # Pinia状态管理
│   │   ├── router/     # 路由配置
│   │   └── utils/      # 工具函数
│   └── package.json
├── backend/            # FastAPI后端
│   ├── src/
│   │   ├── api/        # API路由
│   │   ├── services/   # 业务逻辑
│   │   ├── models/     # 数据模型
│   │   ├── core/       # 核心配置
│   │   └── utils/      # 工具函数
│   └── requirements.txt
├── database/           # 数据库配置
├── scripts/           # 启动脚本
└── docker-compose.yml
```

## 🎯 主要功能

- 用户注册和登录
- 项目管理
- AI对话助手
- 图片生成
- 分镜任务管理

## 🔧 配置

### 环境变量

复制 `.env.example` 到 `.env` 并配置：

```env
# 后端
DATABASE_URL=mysql://user:password@localhost:3306/ai_comic
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-secret-key
ANTHROPIC_API_KEY=your-anthropic-api-key

# 前端
VITE_API_URL=http://localhost:8000
```

## 🚀 部署指南

### GitHub 免费部署（推荐新手）

将项目托管到 GitHub，前端部署到 GitHub Pages，后端部署到 Railway/Render：

```bash
# 1. 推送到 GitHub
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/your-username/ai-comic-platform.git
git push -u origin main

# 2. 按照教程配置
# 详见 GITHUB_DEPLOY.md
```

详细步骤请查看 [GITHUB_DEPLOY.md](./GITHUB_DEPLOY.md)

### VPS 部署

1. **VPS 部署**（推荐）
   ```bash
   # 克隆代码到服务器
   git clone <repository-url> /var/www/ai-comic-platform
   cd /var/www/ai-comic-platform

   # 运行部署脚本
   chmod +x deploy/deploy.sh
   ./deploy/deploy.sh
   ```

2. **PaaS 平台部署**
   - Render: [render.yaml](./deploy/render.yaml)
   - Railway: 使用 Railway CLI 一键部署
   - Vercel: 适合纯前端部署

### 详细部署文档

详见 [DEPLOY.md](./DEPLOY.md)，包含：
- 多种部署方案对比
- 云服务部署步骤
- 安全配置建议
- 监控和维护指南

## 📝 开发指南

详见技术文档中的开发规范和最佳实践。

## 🤝 贡献

欢迎提交Pull Request！

## 📄 许可证

MIT License