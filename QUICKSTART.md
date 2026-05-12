# 🚀 AI漫剧创作平台 - 快速开始指南

## 📋 前置要求

- Docker 和 Docker Compose
- Node.js 18+ (手动开发时)
- Python 3.11+ (手动开发时)
- Anthropic Claude API密钥

## 🎯 快速启动（推荐）

### 1. 克隆项目
```bash
git clone <repository-url>
cd ai-comic-platform
```

### 2. 配置环境变量
```bash
# 复制环境变量模板
cp .env.example .env

# 编辑.env文件，至少配置以下内容：
# ANTHROPIC_API_KEY=your-claude-api-key-here
# SECRET_KEY=your-secret-key-for-production
```

### 3. 一键启动
```bash
# Linux/Mac
./scripts/start.sh

# Windows (PowerShell)
powershell .\scripts\start.ps1
```

### 4. 访问应用
- **前端**: http://localhost:5173
- **后端API**: http://localhost:8000
- **API文档**: http://localhost:8000/docs

## 🔧 手动开发启动

### 后端开发
```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 设置环境变量
export DATABASE_URL="mysql+aiomysql://comic_user:comic_password@localhost:3306/ai_comic"
export REDIS_URL="redis://localhost:6379"
export ANTHROPIC_API_KEY="your-api-key"

# 启动开发服务器
python src/main.py
```

### 前端开发
```bash
cd frontend

# 安装依赖
npm install

# 设置环境变量
# 创建 .env 文件
echo "VITE_API_URL=http://localhost:8000" > .env

# 启动开发服务器
npm run dev
```

## 🗄️ Docker手动管理

### 构建服务
```bash
docker-compose build
```

### 启动服务
```bash
docker-compose up -d
```

### 查看日志
```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend
docker-compose logs -f frontend
```

### 停止服务
```bash
docker-compose down
```

### 重启服务
```bash
docker-compose restart
```

## 📊 数据库管理

### 连接MySQL
```bash
# 使用Docker
docker exec -it ai-comic-mysql mysql -u comic_user -p

# 连接信息
Host: localhost
Port: 3306
User: comic_user
Password: comic_password
Database: ai_comic
```

### 连接Redis
```bash
# 使用Docker
docker exec -it ai-comic-redis redis-cli

# 或使用redis-cli
redis-cli -h localhost -p 6379
```

## 🧪 测试API

### 1. 注册用户
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "password123"
  }'
```

### 2. 登录
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

### 3. 创建项目
```bash
# 先获取token
TOKEN="your-access-token"

curl -X POST http://localhost:8000/api/v1/projects \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "title": "我的第一个漫剧",
    "description": "这是一个测试项目",
    "genre": "modern_city",
    "novel_content": "这是一个关于青春校园的故事..."
  }'
```

## 🐛 常见问题

### Docker启动失败
1. 检查Docker是否运行：`docker ps`
2. 检查端口是否被占用：`netstat -an | grep 3306`
3. 查看详细日志：`docker-compose logs`

### 数据库连接失败
1. 确认MySQL容器正在运行：`docker ps | grep mysql`
2. 检查.env中的数据库配置
3. 等待数据库完全启动：`sleep 30`

### AI功能不工作
1. 确认ANTHROPIC_API_KEY已配置
2. 验证API密钥有效性
3. 查看后端日志中的错误信息

### 前端无法连接后端
1. 检查后端是否启动：访问 http://localhost:8000/health
2. 确认前端VITE_API_URL配置正确
3. 检查浏览器控制台的网络请求

## 📝 开发指南

### 代码结构
```
ai-comic-platform/
├── backend/          # FastAPI后端
│   ├── src/
│   │   ├── api/    # API路由
│   │   ├── core/   # 核心配置
│   │   ├── models/ # 数据模型
│   │   └── services/ # 业务逻辑
│   └── requirements.txt
├── frontend/         # Vue3前端
│   ├── src/
│   │   ├── components/
│   │   ├── views/
│   │   ├── stores/  # Pinia状态
│   │   └── services/ # API调用
│   └── package.json
└── docker-compose.yml
```

### 添加新功能
1. 后端：在 `backend/src/api/` 添加新路由
2. 前端：在 `frontend/src/services/api.ts` 添加API调用
3. 前端：在 `frontend/src/stores/` 添加状态管理

## 🔄 更新和部署

### 拉取最新代码
```bash
git pull origin main
```

### 重新构建和启动
```bash
docker-compose down
docker-compose up -d --build
```

## 📞 获取帮助

- 查看API文档：http://localhost:8000/docs
- 查看技术文档：TECH_DEVELOPMENT_GUIDE.md
- 提交问题：GitHub Issues

## ✨ 功能特性

- ✅ 用户注册和登录
- ✅ 项目管理（创建、编辑、删除）
- ✅ AI对话助手
- ✅ AI生成分镜脚本
- ✅ 聊天历史记录
- ✅ 任务管理
- ✅ 响应式设计
- ✅ 暗黑/明亮主题（未来）

## 🔜 后续开发计划

- [ ] 图片生成功能
- [ ] 角色设计
- [ ] 场景生成
- [ ] 导出功能
- [ ] 团队协作
- [ ] 支付系统

祝您创作愉快！🎨