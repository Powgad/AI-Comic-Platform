# AI漫剧创作平台启动脚本 (PowerShell)

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "AI漫剧创作平台" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan

# 检查Docker是否安装
$dockerCmd = Get-Command docker -ErrorAction SilentlyContinue
if (-not $dockerCmd) {
    Write-Host "❌ Docker未安装，请先安装Docker Desktop" -ForegroundColor Red
    exit 1
}

# 检查.env文件
if (-not (Test-Path .env)) {
    Write-Host "📝 创建环境配置文件..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "⚠️  请编辑 .env 文件，配置必要的环境变量" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "至少需要配置：" -ForegroundColor White
    Write-Host "  - ANTHROPIC_API_KEY (必需：Claude API密钥)" -ForegroundColor White
    Write-Host "  - SECRET_KEY (推荐：生产环境密钥)" -ForegroundColor White
    Write-Host ""
    $continue = Read-Host "按Enter键继续（使用默认配置）"
}

# 停止现有容器
Write-Host "🛑 停止现有容器..." -ForegroundColor Yellow
docker-compose down

# 构建并启动
Write-Host "🚀 构建并启动服务..." -ForegroundColor Green
docker-compose up -d --build

# 等待服务启动
Write-Host "⏳ 等待服务启动..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# 检查服务状态
Write-Host ""
Write-Host "📊 服务状态：" -ForegroundColor Cyan
docker-compose ps

Write-Host ""
Write-Host "==================================" -ForegroundColor Green
Write-Host "✅ 服务启动完成！" -ForegroundColor Green
Write-Host "==================================" -ForegroundColor Green
Write-Host ""
Write-Host "🌐 访问地址：" -ForegroundColor Cyan
Write-Host "  前端：http://localhost:5173" -ForegroundColor White
Write-Host "  后端API：http://localhost:8000" -ForegroundColor White
Write-Host "  API文档：http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "📝 查看日志：" -ForegroundColor Cyan
Write-Host "  docker-compose logs -f [service_name]" -ForegroundColor White
Write-Host ""
Write-Host "🛑 停止服务：" -ForegroundColor Cyan
Write-Host "  docker-compose down" -ForegroundColor White
Write-Host ""
Write-Host "🔄 重启服务：" -ForegroundColor Cyan
Write-Host "  docker-compose restart" -ForegroundColor White
Write-Host ""