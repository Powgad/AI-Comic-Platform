# 🎨 AI漫剧创作平台 - 安装配置指南

## 📦 项目简介

这是一个基于Vue3 + FastAPI + AI技术的漫剧创作平台，提供以下核心功能：

- ✅ **用户系统**：注册、登录、身份认证
- ✅ **项目管理**：创建、编辑、删除漫剧项目
- ✅ **AI助手**：智能对话，提供创作建议
- ✅ **分镜生成**：AI自动生成分镜脚本
- ✅ **聊天记录**：保存所有AI对话历史

## 🛠️ 技术栈

### 后端
- **框架**: FastAPI 0.104
- **数据库**: MySQL 8.0 + Redis 7
- **AI服务**: Anthropic Claude API
- **异步**: asyncio + aiomysql
- **认证**: JWT (python-jose)

### 前端
- **框架**: Vue 3.3 + TypeScript
- **UI库**: Element Plus 2.4
- **状态管理**: Pinia 2.1
- **路由**: Vue Router 4.2
- **构建工具**: Vite 5.0
- **HTTP客户端**: Axios 1.6

## 📁 项目结构

```
ai-comic-platform/
├── backend/                    # 后端服务
│   ├── src/
│   │   ├── api/             # API路由 (认证、项目)
│   │   ├── core/            # 核心配置 (数据库、安全、依赖注入)
│   │   ├── models/          # 数据模型 (用户、项目、任务)
│   │   └── services/        # 业务逻辑 (用户、项目、AI服务)
│   ├── requirements.txt       # Python依赖
│   └── Dockerfile          # 后端容器配置
├── frontend/                  # 前端应用
│   ├── src/
│   │   ├── components/      # Vue组件
│   │   ├── views/          # 页面组件 (登录、仪表板、项目详情)
│   │   ├── router/         # 路由配置
│   │   ├── services/       # API服务层
│   │   ├── stores/         # Pinia状态管理 (用户、项目)
│   │   └── types/         # TypeScript类型定义
│   ├── package.json        # Node依赖
│   └── Dockerfile         # 前端容器配置
├── scripts/                   # 启动脚本
│   ├── start.sh           # Linux/Mac启动脚本
│   └── start.ps1          # Windows启动脚本
├── docker-compose.yml          # Docker编排配置
├── .env.example              # 环境变量模板
└── README.md                # 项目说明

```

## 🚀 快速启动

### 前置要求
- Docker Desktop (推荐) 或 Docker + Docker Compose
- Anthropic Claude API密钥

### 启动步骤

#### 1. 克隆项目
```bash
git clone <repository-url>
cd ai-comic-platform
```

#### 2. 配置环境变量
```bash
# 复制环境变量模板
cp .env.example .env

# 编辑.env文件，至少配置：
# ANTHROPIC_API_KEY=sk-ant-your-api-key-here
```

#### 3. 一键启动
```bash
# Linux/Mac
chmod +x scripts/start.sh
./scripts/start.sh

# Windows (PowerShell)
powershell .\scripts\start.ps1
```

#### 4. 访问应用
- **前端**: http://localhost:5173
- **后端API**: http://localhost:8000
- **API文档**: http://localhost:8000/docs

## 🧪 API端点

### 认证接口
- `POST /api/v1/auth/register` - 用户注册
- `POST /api/v1/auth/login` - 用户登录
- `GET /api/v1/auth/me` - 获取当前用户信息

### 项目接口
- `GET /api/v1/projects` - 获取项目列表
- `POST /api/v1/projects` - 创建项目
- `GET /api/v1/projects/{id}` - 获取项目详情
- `PUT /api/v1/projects/{id}` - 更新项目
- `DELETE /api/v1/projects/{id}` - 删除项目

### 任务接口
- `POST /api/v1/projects/{project_id}/tasks` - 创建任务
- `GET /api/v1/projects/{project_id}/tasks` - 获取任务列表
- `PUT /api/v1/projects/tasks/{task_id}` - 更新任务

### AI功能接口
- `POST /api/v1/projects/{project_id}/generate-storyboard` - AI生成分镜
- `POST /api/v1/projects/{project_id}/chat` - AI对话
- `GET /api/v1/projects/{project_id}/chat` - 获取聊天历史

## 🗄️ Docker服务

### MySQL服务
- **端口**: 3306
- **用户**: comic_user
- **密码**: comic_password
- **数据库**: ai_comic

### Redis服务
- **端口**: 6379
- **用途**: 缓存、会话存储

### 后端服务
- **端口**: 8000
- **重载**: 支持 (开发模式)
- **日志**: 控制台输出

### 前端服务
- **端口**: 5173
- **热更新**: 支持
- **API代理**: /api -> http://localhost:8000

## 📊 数据库结构

### users表
```sql
id (bigint, PK)
email (varchar, unique, index)
username (varchar, unique, index)
hashed_password (varchar)
full_name (varchar)
avatar_url (varchar)
is_active (boolean)
is_verified (boolean)
created_at (datetime)
updated_at (datetime)
```

### projects表
```sql
id (bigint, PK)
user_id (bigint, FK, index)
title (varchar)
description (text)
cover_image_url (varchar)
status (enum: draft, active, completed, archived)
genre (varchar)
novel_content (text)
novel_file_url (varchar)
created_at (datetime)
updated_at (datetime)
```

### tasks表
```sql
id (bigint, PK)
project_id (bigint, FK, index)
title (varchar)
description (text)
task_type (varchar: storyboard, character, scene, dialogue)
status (varchar: pending, in_progress, completed, failed)
input_data (text, JSON)
output_data (text, JSON)
error_message (text)
created_at (datetime)
updated_at (datetime)
```

### chat_messages表
```sql
id (bigint, PK)
project_id (bigint, FK, index)
role (varchar: user, assistant, system)
content (text)
metadata (text, JSON)
created_at (datetime)
```

## 🔐 安全特性

- **JWT认证**: 基于Token的身份验证
- **密码加密**: bcrypt哈希存储
- **CORS配置**: 跨域请求控制
- **输入验证**: Pydantic数据验证
- **SQL注入防护**: ORM参数化查询

## 🧪 开发指南

### 后端开发
```bash
cd backend
pip install -r requirements.txt
python src/main.py
```

### 前端开发
```bash
cd frontend
npm install
npm run dev
```

### 添加新功能
1. 后端：`backend/src/api/` 添加路由
2. 前端：`frontend/src/services/api.ts` 添加API调用
3. 前端：`frontend/src/views/` 添加页面组件

## 🐛 常见问题

### Docker启动失败
```bash
# 检查Docker状态
docker ps

# 查看日志
docker-compose logs

# 重新构建
docker-compose down
docker-compose up -d --build
```

### 数据库连接失败
1. 确认MySQL容器运行：`docker ps | grep mysql`
2. 检查.env中的数据库配置
3. 等待数据库启动：`sleep 30`

### AI功能不工作
1. 验证ANTHROPIC_API_KEY配置
2. 检查API密钥是否有效
3. 查看后端日志错误信息

## 📝 环境变量说明

### 必需配置
- `ANTHROPIC_API_KEY`: Claude API密钥
- `DATABASE_URL`: 数据库连接字符串
- `REDIS_URL`: Redis连接字符串

### 可选配置
- `SECRET_KEY`: JWT签名密钥
- `DEBUG`: 调试模式开关
- `CORS_ORIGINS`: 允许的跨域来源
- `JWT_EXPIRE_MINUTES`: Token过期时间

## 🔜 后续开发

### 短期规划
- [ ] 图片上传和管理
- [ ] 图片生成集成
- [ ] 角色设计功能
- [ ] 场景生成功能
- [ ] 导出功能

### 长期规划
- [ ] 实时协作
- [ ] 团队管理
- [ ] 支付集成
- [ ] 移动端适配
- [ ] 性能优化

## 📞 技术支持

- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health
- **问题反馈**: GitHub Issues
- **技术文档**: 查看项目根目录文档

## ✨ 开始创作

现在您可以开始使用AI漫剧创作平台了！

1. 打开浏览器访问 http://localhost:5173
2. 注册或登录账户
3. 创建您的第一个漫剧项目
4. 粘贴小说内容
5. 与AI助手对话获取创作建议
6. 使用AI生成分镜脚本
7. 查看和管理生成的任务

祝您创作愉快！🎨✨