#!/bin/bash

# AI漫剧创作平台启动脚本

echo "=================================="
echo "AI漫剧创作平台"
echo "=================================="

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo "❌ Docker未安装，请先安装Docker"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose未安装，请先安装Docker Compose"
    exit 1
fi

# 检查.env文件
if [ ! -f .env ]; then
    echo "📝 创建环境配置文件..."
    cp .env.example .env
    echo "⚠️  请编辑 .env 文件，配置必要的环境变量（如 ANTHROPIC_API_KEY）"
    echo ""
    echo "至少需要配置："
    echo "  - ANTHROPIC_API_KEY (必需：Claude API密钥)"
    echo "  - SECRET_KEY (推荐：生产环境密钥)"
    echo ""
    read -p "按Enter键继续（使用默认配置）..."
fi

# 停止现有容器
echo "🛑 停止现有容器..."
docker-compose down

# 构建并启动
echo "🚀 构建并启动服务..."
docker-compose up -d --build

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 10

# 检查服务状态
echo ""
echo "📊 服务状态："
docker-compose ps

echo ""
echo "=================================="
echo "✅ 服务启动完成！"
echo "=================================="
echo ""
echo "🌐 访问地址："
echo "  前端：http://localhost:5173"
echo "  后端API：http://localhost:8000"
echo "  API文档：http://localhost:8000/docs"
echo ""
echo "📝 查看日志："
echo "  docker-compose logs -f [service_name]"
echo ""
echo "🛑 停止服务："
echo "  docker-compose down"
echo ""
echo "🔄 重启服务："
echo "  docker-compose restart"
echo ""