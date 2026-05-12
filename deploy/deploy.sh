#!/bin/bash
# 部署脚本 - 适用于 Linux 服务器

set -e

echo "===================================="
echo "AI 漫剧创作平台部署脚本"
echo "===================================="

# 配置变量
APP_DIR="/var/www/ai-comic-platform"
BACKUP_DIR="/var/backups/ai-comic-platform"
DOMAIN="your-domain.com"  # 修改为你的域名
GIT_REPO="your-git-repo"  # 你的 Git 仓库地址

# 检查是否为 root 用户
if [ "$EUID" -ne 0 ]; then
    echo "请使用 root 用户或 sudo 运行此脚本"
    exit 1
fi

# 1. 安装必要软件
echo "安装必要软件..."
apt update
apt install -y nginx docker.io docker-compose git python3-pip certbot python3-certbot-nginx

# 启动 Docker 服务
systemctl start docker
systemctl enable docker

# 2. 克隆或更新代码
if [ -d "$APP_DIR" ]; then
    echo "更新代码..."
    cd $APP_DIR
    git pull
else
    echo "克隆代码..."
    git clone $GIT_REPO $APP_DIR
    cd $APP_DIR
fi

# 3. 创建必要目录
echo "创建目录..."
mkdir -p $APP_DIR/logs
mkdir -p $APP_DIR/uploads
mkdir -p $BACKUP_DIR

# 4. 配置环境变量
if [ ! -f "$APP_DIR/.env" ]; then
    echo "创建环境变量文件..."
    cp $APP_DIR/deploy/.env.production $APP_DIR/.env
    echo "请编辑 $APP_DIR/.env 文件，配置必要的环境变量"
    read -p "配置完成后按 Enter 继续..."
fi

# 5. 构建前端
echo "构建前端..."
cd $APP_DIR/frontend
npm install
npm run build

# 6. 配置 Nginx
echo "配置 Nginx..."
sed "s/your-domain.com/$DOMAIN/g" $APP_DIR/deploy/nginx.conf > /etc/nginx/sites-available/ai-comic
ln -sf /etc/nginx/sites-available/ai-comic /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# 测试 Nginx 配置
nginx -t

# 7. 获取 SSL 证书
echo "配置 SSL 证书..."
certbot --nginx -d $DOMAIN --non-interactive --agree-tos --email your-email@example.com

# 8. 启动后端服务
echo "启动后端服务..."
cd $APP_DIR
docker-compose -f deploy/docker-compose.prod.yml down
docker-compose -f deploy/docker-compose.prod.yml up -d --build

# 9. 设置定时任务（数据库备份）
echo "配置数据库备份..."
(crontab -l 2>/dev/null; echo "0 2 * * * docker exec ai-comic-mysql mysqldump -u root -p\${MYSQL_ROOT_PASSWORD} ai_comic > $BACKUP_DIR/db_backup_\$(date +\%Y\%m\%d).sql") | crontab -

# 10. 重启 Nginx
echo "重启 Nginx..."
systemctl restart nginx

echo "===================================="
echo "部署完成！"
echo "===================================="
echo "访问地址：https://$DOMAIN"
echo "API 文档：https://$DOMAIN/docs"
echo ""
echo "查看日志："
echo "  docker-compose -f deploy/docker-compose.prod.yml logs -f"
echo ""
echo "数据库备份：$BACKUP_DIR"
