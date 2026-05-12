# 部署指南

本文档介绍如何将 AI 漫剧创作平台部署到个人网站。

## 部署方案对比

| 方案 | 适合场景 | 优点 | 缺点 | 费用 |
|------|---------|------|------|------|
| **VPS 自建** | 技术较强用户 | 完全控制、成本低 | 需运维能力 | ￥30-100/月 |
| **云服务器** | 企业/稳定需求 | 高可用、免运维 | 成本较高 | ￥200-1000/月 |
| **PaaS 平台** | 快速部署 | 一键部署、自动扩缩容 | 限制较多 | 按量计费 |
| **分离部署** | 有现有网站 | 灵活集成 | 配置复杂 | 取决于现有服务 |

---

## 方案一：VPS 自建（推荐）

### 准备工作

1. **购买 VPS**
   - 腾讯云轻量应用服务器：https://cloud.tencent.com/product/lighthouse
   - 阿里云 ECS：https://www.aliyun.com/product/ecs
   - 推荐配置：2核4G，5M带宽，40G SSD

2. **准备域名**
   - 购买域名（阿里云、腾讯云、Cloudflare 等）
   - 配置 DNS A 记录指向服务器 IP

### 部署步骤

```bash
# 1. SSH 登录服务器
ssh root@your-server-ip

# 2. 上传代码（方法一：git）
git clone your-repo-url /var/www/ai-comic-platform
cd /var/www/ai-comic-platform

# 上传代码（方法二：scp）
scp -r ./ai-comic-platform root@your-server-ip:/var/www/

# 3. 运行部署脚本
chmod +x deploy/deploy.sh
./deploy/deploy.sh

# 4. 配置环境变量
nano .env
# 填写 ANTHROPIC_API_KEY 等必要配置

# 5. 重启服务
docker-compose -f deploy/docker-compose.prod.yml restart
```

### 常用命令

```bash
# 查看服务状态
docker-compose -f deploy/docker-compose.prod.yml ps

# 查看日志
docker-compose -f deploy/docker-compose.prod.yml logs -f

# 更新代码
cd /var/www/ai-comic-platform
git pull
docker-compose -f deploy/docker-compose.prod.yml up -d --build

# 数据库备份
docker exec ai-comic-mysql mysqldump -u root -p ai_comic > backup.sql
```

---

## 方案二：云服务部署

### 阿里云部署

1. **购买云服务**
   - ECS（计算）
   - RDS MySQL（数据库）
   - Redis（缓存）

2. **部署架构**
   ```
   负载均衡 → ECS → 应用服务
               ↓
            RDS MySQL
               ↓
              Redis
   ```

3. **配置步骤**
   - 修改 `.env.production` 中的数据库连接为 RDS 地址
   - 使用阿里云 OSS 存储上传文件
   - 配置 SLB 负载均衡

### 腾讯云部署

1. **购买云服务**
   - 轻量应用服务器（含 Docker）
   - 云数据库 MySQL
   - 云数据库 Redis

2. **使用云函数**（无服务器方案）
   - 将后端改造为云函数
   - 前端部署到对象存储 + CDN

---

## 方案三：PaaS 平台部署

### Render

```yaml
# render.yaml
services:
  - type: web
    name: ai-comic-backend
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn src.main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: DATABASE_URL
        fromDatabase:
          name: ai-comic-db
          property: connectionString
      - key: REDIS_URL
        fromRedis:
          name: ai-comic-redis
          property: connectionString

  - type: web
    name: ai-comic-frontend
    env: node
    buildCommand: npm run build
    startCommand: npm run preview
    envVars:
      - key: VITE_API_URL
        value: https://ai-comic-backend.onrender.com
```

### Railway

```bash
# 安装 Railway CLI
npm install -g @railway/cli

# 登录
railway login

# 初始化项目
railway init

# 添加服务
railway add
railway up

# 添加环境变量
railway variables set ANTHROPIC_API_KEY=your-key
```

### Vercel（仅前端）

```bash
# 安装 Vercel CLI
npm i -g vercel

# 部署前端
cd frontend
vercel

# 配置环境变量
vercel env add VITE_API_URL production
```

---

## 方案四：分离部署

如果你已有个人网站，可以：

### 前端部署

1. **构建前端**
   ```bash
   cd frontend
   npm install
   npm run build
   ```

2. **部署到**
   - **Vercel/Netlify**：连接 GitHub 仓库自动部署
   - **静态托管**：上传 `dist` 目录到你的网站
   - **CDN**：使用阿里云 CDN、Cloudflare

3. **配置 API 地址**
   ```javascript
   // vite.config.ts
   server: {
     proxy: {
       '/api': {
         target: 'https://your-api-domain.com',
         changeOrigin: true
       }
     }
   }
   ```

### 后端部署

将后端部署到支持 Python 的服务：
- PythonAnywhere
- Heroku
- Railway
- 自己的 VPS

---

## 安全建议

### 1. 环境变量

```bash
# 生成强密钥
openssl rand -hex 32  # 用于 SECRET_KEY
openssl rand -hex 32  # 用于 JWT_SECRET_KEY
```

### 2. 防火墙配置

```bash
# UFW 防火墙
ufw allow 22/tcp    # SSH
ufw allow 80/tcp    # HTTP
ufw allow 443/tcp   # HTTPS
ufw enable
```

### 3. SSL 证书

```bash
# 使用 Let's Encrypt
certbot --nginx -d your-domain.com

# 自动续期
certbot renew --dry-run
```

### 4. 数据库安全

- 不要使用 root 账户连接数据库
- 配置数据库只允许本地连接
- 定期备份数据库

---

## 监控和维护

### 日志查看

```bash
# Docker 日志
docker-compose -f deploy/docker-compose.prod.yml logs -f backend
docker-compose -f deploy/docker-compose.prod.yml logs -f celery-worker

# Nginx 日志
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log
```

### 数据库备份

```bash
# 手动备份
docker exec ai-comic-mysql mysqldump -u root -p ai_comic > backup.sql

# 恢复
docker exec -i ai-comic-mysql mysql -u root -p ai_comic < backup.sql
```

### 定期更新

```bash
# 更新系统
apt update && apt upgrade -y

# 更新 Docker
docker-compose pull
docker-compose up -d
```

---

## 常见问题

### Q: 部署后 502 错误？
A: 检查后端服务是否启动：`docker-compose ps`

### Q: 图片上传失败？
A: 检查 uploads 目录权限和 MAX_UPLOAD_SIZE 配置

### Q: API 响应慢？
A: AI 请求需要时间，可增加 `proxy_read_timeout` 或使用异步任务

### Q: 数据库连接失败？
A: 检查 DATABASE_URL 配置和数据库服务状态

---

## 费用估算

### 最低配置方案
- VPS（2核2G）：￥30/月
- 域名：￥50/年
- **总计：约 ￥410/年**

### 推荐配置方案
- VPS（2核4G）：￥80/月
- 云数据库 MySQL：￥100/月
- 对象存储 OSS：￥10/月
- 域名：￥50/年
- **总计：约 ￥2340/年**

---

## 联系支持

如遇到部署问题，请检查：
1. [项目 GitHub Issues](https://github.com/your-repo/issues)
2. [部署日志](deploy/docker-compose.prod.yml logs)
3. 服务器资源使用情况
