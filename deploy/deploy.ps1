# Windows 服务器部署脚本
# 适用于使用 IIS 的 Windows Server

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "AI 漫剧创作平台部署脚本 (Windows)" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan

# 配置变量
$APP_DIR = "C:\inetpub\ai-comic-platform"
$SITE_NAME = "AI Comic Platform"
$PORT = 8000

# 检查管理员权限
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "请以管理员身份运行此脚本" -ForegroundColor Red
    exit 1
}

# 1. 安装必要软件
Write-Host "检查必要软件..." -ForegroundColor Yellow

# 检查 Docker
$dockerInstalled = Get-Command docker -ErrorAction SilentlyContinue
if (-not $dockerInstalled) {
    Write-Host "Docker 未安装，请先安装 Docker Desktop" -ForegroundColor Red
    Write-Host "下载地址：https://www.docker.com/products/docker-desktop"
    exit 1
}

# 检查 Node.js
$nodeInstalled = Get-Command node -ErrorAction SilentlyContinue
if (-not $nodeInstalled) {
    Write-Host "Node.js 未安装，请先安装 Node.js" -ForegroundColor Red
    Write-Host "下载地址：https://nodejs.org/"
    exit 1
}

# 2. 创建应用目录
Write-Host "创建应用目录..." -ForegroundColor Yellow
if (-not (Test-Path $APP_DIR)) {
    New-Item -ItemType Directory -Path $APP_DIR -Force
}

# 3. 克隆代码（如果需要）
# git clone your-repo-url $APP_DIR

# 4. 构建前端
Write-Host "构建前端..." -ForegroundColor Yellow
Set-Location "$APP_DIR\frontend"
npm install
npm run build

# 5. 配置环境变量
Write-Host "配置环境变量..." -ForegroundColor Yellow
if (-not (Test-Path "$APP_DIR\.env")) {
    Copy-Item "$APP_DIR\deploy\.env.production" "$APP_DIR\.env"
    Write-Host "请编辑 .env 文件配置环境变量" -ForegroundColor Yellow
    notepad "$APP_DIR\.env"
}

# 6. 启动后端服务
Write-Host "启动后端服务..." -ForegroundColor Yellow
Set-Location $APP_DIR
docker-compose -f deploy/docker-compose.prod.yml up -d --build

# 7. 配置 IIS（可选）
Write-Host "配置 IIS..." -ForegroundColor Yellow
$importModule = Get-Module -ListAvailable WebAdministration
if (-not $importModule) {
    Import-Module WebAdministration
}

# 检查站点是否存在
$siteExists = Get-Website -Name $SITE_NAME -ErrorAction SilentlyContinue
if (-not $siteExists) {
    # 创建应用池
    New-WebAppPool -Name $SITE_NAME -Force
    Set-ItemProperty -Path "IIS:\AppPools\$SITE_NAME" -Name managedPipelineMode -Value 0  # Integrated
    Set-ItemProperty -Path "IIS:\AppPools\$SITE_NAME" -Name managedRuntimeVersion -Value ""  # No Managed Code

    # 创建站点
    New-Website -Name $SITE_NAME -PhysicalPath "$APP_DIR\frontend\dist" -Port 80

    # 配置反向代理（需要安装 URL Rewrite 模块）
    Write-Host "需要安装 IIS URL Rewrite 模块以支持 API 反向代理" -ForegroundColor Yellow
    Write-Host "下载地址：https://www.iis.net/downloads/microsoft/url-rewrite" -ForegroundColor Yellow
}

Write-Host "====================================" -ForegroundColor Green
Write-Host "部署完成！" -ForegroundColor Green
Write-Host "====================================" -ForegroundColor Green
Write-Host ""
Write-Host "访问地址：http://localhost" -ForegroundColor Cyan
Write-Host "后端 API：http://localhost:$PORT" -ForegroundColor Cyan
Write-Host "API 文档：http://localhost:$PORT/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "查看日志：" -ForegroundColor Cyan
Write-Host "  docker-compose -f deploy/docker-compose.prod.yml logs -f" -ForegroundColor Cyan
